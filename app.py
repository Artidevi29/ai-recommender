import streamlit as st
import pandas as pd
import numpy as np
import io

st.set_page_config(page_title="AI Travel & Food Recommender", layout="wide")

st.title("🌍 AI Travel & Food Recommender System")
st.markdown("---")

# Sidebar for file upload
st.sidebar.header("📁 Upload Your Data Files")

uploaded_files = st.sidebar.file_uploader(
    "Choose CSV or Excel files", 
    type=['csv', 'xlsx', 'xls'], 
    accept_multiple_files=True,
    help="Upload CSV (.csv) or Excel (.xlsx, .xls) files"
)

if uploaded_files:
    # Let user select which file to use
    file_names = [file.name for file in uploaded_files]
    selected_file = st.sidebar.selectbox("📂 Select a dataset:", file_names)
    
    # Find the selected file object
    selected_file_obj = [f for f in uploaded_files if f.name == selected_file][0]
    
    # Load the file based on extension
    try:
        if selected_file.endswith('.csv'):
            # Try different encodings for CSV
            encodings = ['utf-8', 'latin1', 'iso-8859-1', 'cp1252']
            df = None
            for encoding in encodings:
                try:
                    selected_file_obj.seek(0)
                    df = pd.read_csv(selected_file_obj, encoding=encoding)
                    st.sidebar.success(f"✅ Loaded with {encoding} encoding")
                    break
                except:
                    continue
            if df is None:
                st.error("Could not read CSV file. Please check file format.")
                st.stop()
        else:  # Excel file
            df = pd.read_excel(selected_file_obj)
        
        st.success(f"✅ Loaded {len(df):,} records from {selected_file}")
        
        # Show column info in sidebar
        with st.sidebar.expander("📋 Column Information"):
            st.write("**Available columns:**")
            for col in df.columns:
                st.write(f"- {col}")
        
    except Exception as e:
        st.error(f"Error loading file: {str(e)}")
        st.stop()
    
    # ========== INTERACTIVE SEARCH SECTION ==========
    st.subheader("🔍 Find Places Near You")
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    
    # ===== COLUMN DETECTION =====
    # Find location columns (city, area, address)
    location_cols = [col for col in df.columns if any(word in col.lower() for word in ['city', 'location', 'address', 'region', 'town', 'district'])]
    
    # Find area/neighborhood columns
    area_cols = [col for col in df.columns if any(word in col.lower() for word in ['area', 'neighborhood', 'sector', 'block', 'zone', 'locality'])]
    
    # Find rating columns
    rating_cols = [col for col in df.columns if any(word in col.lower() for word in ['rating', 'score', 'stars', 'rate'])]
    
    # Find name columns
    name_cols = [col for col in df.columns if any(word in col.lower() for word in ['name', 'title', 'place', 'restaurant', 'hotel', 'attraction'])]
    
    # Find type/category columns
    type_cols = [col for col in df.columns if any(word in col.lower() for word in ['type', 'category', 'cuisine', 'food', 'cafe'])]
    
    # Check if columns were found
    if not location_cols and not area_cols:
        st.warning("⚠️ No location columns found. Using first column as identifier.")
    
    with col1:
        if location_cols:
            city_col = location_cols[0]
            unique_values = df[city_col].dropna().unique()
            if len(unique_values) > 0:
                selected_city = st.selectbox("📍 Select City/Location:", ["All Locations"] + sorted(unique_values))
            else:
                selected_city = "All Locations"
                st.warning(f"No unique values found in {city_col}")
        else:
            selected_city = "All Locations"
            city_col = None
            st.info("No city column detected. You can still filter by area if available.")
    
    with col2:
        if area_cols and not selected_city == "All Locations" and city_col:
            area_col = area_cols[0]
            filtered_df = df[df[city_col] == selected_city]
            unique_areas = filtered_df[area_col].dropna().unique()
            selected_area = st.selectbox("🗺️ Select Area/Neighborhood:", ["All Areas"] + sorted(unique_areas))
        elif area_cols:
            area_col = area_cols[0]
            unique_areas = df[area_col].dropna().unique()
            selected_area = st.selectbox("🗺️ Select Area/Neighborhood:", ["All Areas"] + sorted(unique_areas))
        else:
            selected_area = "All Areas"
            area_col = None
    
    with col3:
        if type_cols:
            type_col = type_cols[0]
            unique_types = df[type_col].dropna().unique()
            selected_type = st.selectbox("🍽️ Place Type/Cuisine:", ["All Types"] + sorted(unique_types))
        else:
            selected_type = "All Types"
            type_col = None
    
    # Rating filter
    if rating_cols:
        rating_col = rating_cols[0]
        col4, col5 = st.columns(2)
        with col4:
            min_rating = st.slider("⭐ Minimum Rating:", 
                                 float(df[rating_col].min()), 
                                 float(df[rating_col].max()), 
                                 float(df[rating_col].min()), 
                                 0.1)
        with col5:
            num_results = st.slider("Number of recommendations:", 5, 50, 10)
    else:
        rating_col = None
        min_rating = 0
        num_results = st.slider("Number of recommendations:", 5, 50, 10)
        st.info("ℹ️ No rating column found. Showing results without rating filter.")
    
    # ========== APPLY FILTERS ==========
    filtered_data = df.copy()
    
    # Apply city filter
    if selected_city != "All Locations" and city_col:
        filtered_data = filtered_data[filtered_data[city_col] == selected_city]
    
    # Apply area filter
    if selected_area != "All Areas" and area_col:
        filtered_data = filtered_data[filtered_data[area_col] == selected_area]
    
    # Apply type filter
    if selected_type != "All Types" and type_col:
        filtered_data = filtered_data[filtered_data[type_col] == selected_type]
    
    # Apply rating filter
    if rating_col:
        filtered_data = filtered_data[filtered_data[rating_col] >= min_rating]
    
    # Get name column (or use first column if none found)
    name_col = name_cols[0] if name_cols else df.columns[0]
    
    # ========== SHOW RESULTS ==========
    st.markdown("---")
    st.subheader(f"🎯 Top {num_results} Recommendations")
    
    if len(filtered_data) == 0:
        st.warning("😕 No places found matching your criteria. Try different filters!")
    else:
        # Sort by rating if available
        if rating_col:
            filtered_data = filtered_data.nlargest(num_results, rating_col)
        else:
            filtered_data = filtered_data.head(num_results)
        
        # Summary
        location_summary = selected_city if selected_city != "All Locations" else "your selected area"
        st.info(f"📍 Found {len(filtered_data)} places matching your criteria in {location_summary}")
        
        # Display results in cards
        for idx, (i, row) in enumerate(filtered_data.iterrows()):
            place_name = row[name_col]
            
            # Get rating info
            if rating_col:
                rating_value = row[rating_col]
                rating_display = f"⭐ Rating: {rating_value:.1f}/5.0"
            else:
                rating_display = "⭐ No rating available"
            
            # Get location info
            location_info = ""
            if city_col and selected_city == "All Locations":
                location_info += f"📍 {row[city_col]}"
            if area_col and selected_area == "All Areas" and area_col in row and pd.notna(row[area_col]):
                if location_info:
                    location_info += f" • {row[area_col]}"
                else:
                    location_info += f"📍 {row[area_col]}"
            
            # Get type info
            type_info = ""
            if type_col and pd.notna(row[type_col]):
                type_info = f"🍽️ {row[type_col]}"
            
            st.markdown(f"""
            <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        padding: 1rem; border-radius: 10px; margin: 0.5rem 0; color: white;'>
                <h3>🌟 #{idx+1}: {place_name}</h3>
                <p>{rating_display}</p>
                <p>{location_info}</p>
                <p>{type_info}</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Show data summary
    with st.expander("📊 View Detailed Data"):
        st.dataframe(filtered_data)
        st.write(f"**Total records in filtered data:** {len(filtered_data)}")
        st.write(f"**Original file:** {selected_file}")

else:
    st.info("""
    ### 📝 How to use this app:
    
    **Step 1:** Upload your files (CSV or Excel) using the sidebar on the left
    
    **Step 2:** Select a dataset from the dropdown
    
    **Step 3:** Choose your filters:
    - 📍 **City/Location** - Where do you want to go?
    - 🗺️ **Area/Neighborhood** - Specific locality?
    - 🍽️ **Place Type** - Restaurant, Cafe, Attraction?
    - ⭐ **Minimum Rating** - Quality filter
    
    **Step 4:** Get personalized recommendations!
    
    ---
    
    ### 📋 What your data should have:
    
    | Column Type | Example Names | Required? |
    |-------------|--------------|-----------|
    | **Name** | name, title, place_name | ✅ Required |
    | **Location** | city, location, address | ✅ Recommended |
    | **Area** | area, neighborhood, sector | ⭐ Optional |
    | **Rating** | rating, score, stars | ⭐ Optional |
    | **Type** | type, category, cuisine | ⭐ Optional |
    
    ---
    
    ### 🔧 Tips:
    - Upload multiple files and switch between them
    - The app automatically detects columns by name
    - Works with both CSV and Excel files
    - No rating column? No problem - still works!
    """)
    
    # Show sample structure
    with st.expander("📖 Need sample data format?"):
        st.code("""
# Sample CSV format:
name,city,area,rating,type
Cafe A,Lahore,Gulberg,4.8,Cafe
Restaurant B,Karachi,DHA,4.5,Restaurant
Hotel C,Islamabad,F-7,4.2,Hotel
        """)
