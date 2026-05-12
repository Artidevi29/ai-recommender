import streamlit as st
import pandas as pd
import numpy as np
import re
from pathlib import Path
import io

st.set_page_config(page_title="AI Travel & Food Recommender", layout="wide")

st.title("🌍 AI Travel & Food Recommender System")
st.markdown("---")

# ========== HELPER FUNCTIONS ==========

def extract_location_from_address(address):
    """Extract city and area from address string"""
    if pd.isna(address):
        return "Unknown", "Unknown"
    
    address = str(address)
    
    # Karachi areas mapping
    karachi_areas = {
        'Saddar': ['saddar', 'dr daud pota', 'artillery maidan'],
        'DHA': ['dha', 'defence', 'phase'],
        'Clifton': ['clifton', 'captain fareed', 'block a', 'sindhi muslim'],
        'Gulshan': ['gulshan', 'gulshan-e-iqbal', 'gulshan e iqbal'],
        'Johar': ['johar', 'gulistan-e-johar', 'gulistan e johar'],
        'Bahadurabad': ['bahadurabad'],
        'Nazimabad': ['nazimabad'],
        'Malir': ['malir', 'malir cantt'],
        'Cantt': ['cantonment', 'cantt', 'karachi cantonment'],
        'PECHS': ['pechs', 'fowder lines'],
        'Shah Faisal': ['shah faisal', 'shah-faisal'],
        'Gulshan-e-Maymar': ['gulshanaymaymar', 'maymar'],
        'Baldia': ['baldia'],
        'Bin Qasim': ['bin qasim'],
        'Liaquatabad': ['liaquatabad'],
        'Korangi': ['korangi'],
        'Landhi': ['landhi'],
        'North Karachi': ['north karachi'],
        'Orangi': ['orangi']
    }
    
    # Check for Karachi areas
    area = "Unknown"
    for area_name, keywords in karachi_areas.items():
        if any(keyword.lower() in address.lower() for keyword in keywords):
            area = area_name
            break
    
    # Detect city
    city = "Unknown"
    if 'karachi' in address.lower():
        city = "Karachi"
    elif 'lahore' in address.lower():
        city = "Lahore"
    elif 'islamabad' in address.lower():
        city = "Islamabad"
    elif 'rawalpindi' in address.lower():
        city = "Rawalpindi"
    elif 'faisalabad' in address.lower():
        city = "Faisalabad"
    
    return city, area

def detect_columns(df):
    """Intelligently detect column types"""
    cols = df.columns.str.lower()
    
    # Find name column
    name_cols = [col for col in df.columns if any(word in col.lower() for word in ['name', 'title', 'place', 'restaurant', 'cafe', 'hotel', 'destination'])]
    name_col = name_cols[0] if name_cols else df.columns[0]
    
    # Find rating column
    rating_cols = [col for col in df.columns if any(word in col.lower() for word in ['rating', 'review', 'score', 'stars'])]
    rating_col = rating_cols[0] if rating_cols else None
    
    # Find address/location column
    address_cols = [col for col in df.columns if any(word in col.lower() for word in ['address', 'location', 'place', 'area', 'city', 'review_points_address'])]
    address_col = address_cols[0] if address_cols else None
    
    # Find reviews count column
    reviews_cols = [col for col in df.columns if 'review' in col.lower() and 'count' not in col.lower() or col.lower() == 'reviews']
    reviews_col = reviews_cols[0] if reviews_cols else None
    
    return {
        'name_col': name_col,
        'rating_col': rating_col,
        'address_col': address_col,
        'reviews_col': reviews_col
    }

def extract_areas_from_data(df, address_col=None):
    """Extract all unique areas from the dataset"""
    areas = set()
    
    if address_col and address_col in df.columns:
        for addr in df[address_col].dropna():
            _, area = extract_location_from_address(addr)
            if area != "Unknown":
                areas.add(area)
    
    # Also check for area-specific column names
    for col in df.columns:
        if any(area_word in col.lower() for area_word in ['area', 'neighborhood', 'sector', 'block', 'town']):
            areas.update(df[col].dropna().unique())
    
    return sorted(list(areas))

# ========== SIDEBAR - FILE MANAGEMENT ==========
st.sidebar.header("📁 Your Data Files")

# Note: Since files are on Google Drive, users need to download them first
st.sidebar.info("""
### 📂 To use your data:
1. Download files from Google Drive
2. Upload them below
3. Or place them in the same folder as this app
""")

uploaded_files = st.sidebar.file_uploader(
    "Upload CSV or Excel files",
    type=['csv', 'xlsx', 'xls'],
    accept_multiple_files=True,
    help="Upload files from your Google Drive folder"
)

# Also check for local files
import glob
local_files = glob.glob("*.csv") + glob.glob("*.xlsx") + glob.glob("*.xls")
local_files = [f for f in local_files if not f.startswith('~')]

all_available_files = []

if uploaded_files:
    all_available_files.extend([f.name for f in uploaded_files])
if local_files:
    all_available_files.extend(local_files)

if not all_available_files:
    st.info("""
    ### 🚀 Welcome to AI Travel & Food Recommender!
    
    **To get started:**
    
    1. 📥 **Download your files** from [Google Drive](https://drive.google.com/drive/folders/1IlM5S1Tidd8RkLZ93MZGT0dmGYcllpZk)
    2. 📤 **Upload them here** using the sidebar file uploader
    3. 🎯 **Start searching** for places by area!
    
    ### 📊 Your data includes:
    - 🍽️ **Restaurants** in Karachi, Lahore, Islamabad, Rawalpindi, Faisalabad
    - 🏙️ **Specific areas** (Saddar, DHA, Clifton, Gulshan, Johar, and more!)
    - 🌄 **Tourist destinations** across Pakistan
    - ⭐ **Reviews and ratings** for thousands of places
    
    ### 🎯 What you can do:
    - Search by **area** (e.g., "Find top restaurants in Saddar")
    - Filter by **city** (Karachi, Lahore, etc.)
    - Sort by **rating** and **reviews**
    - Discover the **best places** near you!
    """)
    st.stop()

# File selection
selected_file = st.sidebar.selectbox("📄 Select a dataset:", all_available_files)

# Load the selected file
@st.cache_data
def load_file(file_name, uploaded_files):
    """Load and cache file data"""
    # Check if it's uploaded or local
    file_obj = None
    for uploaded in uploaded_files:
        if uploaded.name == file_name:
            file_obj = uploaded
            break
    
    try:
        if file_name.endswith('.csv'):
            if file_obj:
                # Try different encodings
                for encoding in ['utf-8', 'latin1', 'iso-8859-1', 'cp1252']:
                    try:
                        file_obj.seek(0)
                        df = pd.read_csv(file_obj, encoding=encoding)
                        return df
                    except:
                        continue
                return None
            else:
                return pd.read_csv(file_name)
        else:
            if file_obj:
                return pd.read_excel(file_obj)
            else:
                return pd.read_excel(file_name)
    except Exception as e:
        st.error(f"Error loading {file_name}: {str(e)}")
        return None

df = load_file(selected_file, uploaded_files)

if df is None:
    st.error(f"Could not load {selected_file}")
    st.stop()

# ========== MAIN APP INTERFACE ==========
st.success(f"✅ Loaded **{len(df):,}** records from **{selected_file}**")

# Detect columns
col_info = detect_columns(df)
name_col = col_info['name_col']
rating_col = col_info['rating_col']
address_col = col_info['address_col']
reviews_col = col_info['reviews_col']

# Show detected columns
with st.sidebar.expander("🔍 Detected Columns"):
    st.write(f"**Name column:** {name_col}")
    st.write(f"**Rating column:** {rating_col if rating_col else 'Not found'}")
    st.write(f"**Address column:** {address_col if address_col else 'Not found'}")
    st.write(f"**Reviews column:** {reviews_col if reviews_col else 'Not found'}")

# Extract location data if address column exists
if address_col:
    st.sidebar.success("📍 Extracting location data from addresses...")
    
    # Extract city and area for each row
    location_data = df[address_col].apply(lambda x: extract_location_from_address(x))
    df['extracted_city'] = [loc[0] for loc in location_data]
    df['extracted_area'] = [loc[1] for loc in location_data]
    
    # Get unique cities and areas
    available_cities = [c for c in df['extracted_city'].unique() if c != "Unknown"]
    available_areas = [a for a in df['extracted_area'].unique() if a != "Unknown"]
    
    if not available_areas:
        # Try to find area from column names
        available_areas = extract_areas_from_data(df, address_col)
else:
    available_cities = []
    available_areas = extract_areas_from_data(df, None)

# ========== FILTER SECTION ==========
st.subheader("🔍 Find Places by Location & Area")
st.markdown("---")

col1, col2, col3, col4 = st.columns(4)

with col1:
    # City filter
    if available_cities:
        city_options = ["All Cities"] + available_cities
        selected_city = st.selectbox("📍 City:", city_options)
    else:
        selected_city = "All Cities"
        st.info("No city data detected")

with col2:
    # Area filter
    if available_areas:
        area_options = ["All Areas"] + available_areas
        selected_area = st.selectbox("🗺️ Area/Neighborhood:", area_options)
    else:
        selected_area = "All Areas"
        if not available_areas:
            st.info("No area data detected - try a different file")

with col3:
    # Rating filter
    if rating_col:
        min_rating = st.slider("⭐ Minimum Rating:", 
                             0.0, 5.0, 
                             float(df[rating_col].min()) if not pd.isna(df[rating_col].min()) else 0.0,
                             0.1)
    else:
        min_rating = 0.0
        st.info("No ratings in this file")

with col4:
    # Number of results
    num_results = st.number_input("Number of results:", 5, 50, 10)

# ========== APPLY FILTERS ==========
filtered_df = df.copy()

# Apply city filter
if selected_city != "All Cities" and 'extracted_city' in filtered_df.columns:
    filtered_df = filtered_df[filtered_df['extracted_city'] == selected_city]

# Apply area filter
if selected_area != "All Areas":
    if 'extracted_area' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df['extracted_area'] == selected_area]
    elif address_col:
        # Filter by address contains area name
        filtered_df = filtered_df[filtered_df[address_col].str.contains(selected_area, case=False, na=False)]

# Apply rating filter
if rating_col and min_rating > 0:
    filtered_df = filtered_df[filtered_df[rating_col] >= min_rating]

# Sort and limit
if rating_col:
    filtered_df = filtered_df.nlargest(num_results, rating_col)
else:
    filtered_df = filtered_df.head(num_results)

# ========== DISPLAY RESULTS ==========
st.markdown("---")
st.subheader(f"🎯 Top {len(filtered_df)} Recommendations")

if len(filtered_df) == 0:
    st.warning("😕 No places found matching your criteria. Try different filters or another file!")
else:
    # Display results in cards
    for idx, (i, row) in enumerate(filtered_df.iterrows()):
        place_name = row[name_col]
        
        # Rating display
        if rating_col and pd.notna(row[rating_col]):
            rating_display = f"⭐ **Rating:** {row[rating_col]:.1f}/5.0"
        else:
            rating_display = "⭐ No rating available"
        
        # Reviews count
        if reviews_col and pd.notna(row[reviews_col]):
            reviews_display = f"📝 **Reviews:** {row[reviews_col]}"
        else:
            reviews_display = ""
        
        # Location display
        location_display = ""
        if 'extracted_city' in row and row['extracted_city'] != "Unknown":
            location_display += f"📍 **City:** {row['extracted_city']}"
        if 'extracted_area' in row and row['extracted_area'] != "Unknown":
            location_display += f" • **Area:** {row['extracted_area']}"
        elif address_col and pd.notna(row[address_col]):
            # Show first part of address
            address_short = str(row[address_col])[:100]
            location_display += f"📍 **Location:** {address_short}..."
        
        # Card background based on rating
        if rating_col and pd.notna(row[rating_col]):
            if row[rating_col] >= 4.5:
                gradient = "linear-gradient(135deg, #11998e 0%, #38ef7d 100%)"
            elif row[rating_col] >= 4.0:
                gradient = "linear-gradient(135deg, #667eea 0%, #764ba2 100%)"
            else:
                gradient = "linear-gradient(135deg, #f093fb 0%, #f5576c 100%)"
        else:
            gradient = "linear-gradient(135deg, #667eea 0%, #764ba2 100%)"
        
        st.markdown(f"""
        <div style='background: {gradient}; 
                    padding: 1.2rem; border-radius: 10px; margin: 0.5rem 0; color: white;'>
            <h3>🌟 #{idx+1}: {place_name}</h3>
            <p>{rating_display}</p>
            <p>{reviews_display}</p>
            <p>{location_display}</p>
        </div>
        """, unsafe_allow_html=True)

# ========== DATA PREVIEW ==========
with st.expander("📊 View Data Preview"):
    st.dataframe(df.head(20))
    
    # Show column info
    st.write("### Column Information:")
    col_df = pd.DataFrame({
        'Column Name': df.columns,
        'Data Type': df.dtypes.values,
        'Non-Null Count': df.count().values,
        'Unique Values': [df[col].nunique() for col in df.columns]
    })
    st.dataframe(col_df)

# ========== STATISTICS ==========
with st.expander("📈 Dataset Statistics"):
    st.write(f"**Total records:** {len(df):,}")
    st.write(f"**Columns:** {len(df.columns)}")
    
    if rating_col:
        st.write(f"**Average Rating:** {df[rating_col].mean():.2f}/5.0")
        st.write(f"**Highest Rating:** {df[rating_col].max():.1f}")
        st.write(f"**Lowest Rating:** {df[rating_col].min():.1f}")
    
    if available_areas:
        st.write(f"**Areas detected:** {', '.join(available_areas[:10])}")
        if len(available_areas) > 10:
            st.write(f"*... and {len(available_areas)-10} more*")
    
    st.success("🎉 Ready to explore! Try different files and filters to discover the best places!")
