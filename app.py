import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import io

st.set_page_config(page_title="AI Travel & Food Recommender", layout="wide")

st.title("🌍 AI Travel & Food Recommender System")
st.markdown("---")

# File uploader for cloud deployment
st.sidebar.header("📁 Upload Your CSV Files")

uploaded_files = st.sidebar.file_uploader(
    "Choose CSV files", 
    type=['csv'], 
    accept_multiple_files=True,
    help="Upload one or more CSV files with your places, restaurants, or cafes data"
)

if uploaded_files:
    st.sidebar.success(f"✅ {len(uploaded_files)} file(s) uploaded successfully!")
    
    # Process each uploaded file
    for file in uploaded_files:
        df = pd.read_csv(file)
        
        st.subheader(f"📄 {file.name}")
        st.write(f"**Rows:** {len(df)} | **Columns:** {len(df.columns)}")
        
        # Show preview
        st.dataframe(df.head(10))
        
        # Show column info
        with st.expander(f"📋 Column Information for {file.name}"):
            col_info = pd.DataFrame({
                'Column Name': df.columns,
                'Data Type': df.dtypes.values,
                'Non-Null Count': df.count().values,
                'Unique Values': [df[col].nunique() for col in df.columns]
            })
            st.dataframe(col_info)
        
        # Recommendations
        st.subheader(f"🎯 Recommendations from {file.name}")
        
        # Find rating column
        rating_cols = [col for col in df.columns if any(word in col.lower() for word in ['rating', 'score', 'stars', 'review'])]
        
        if rating_cols:
            rating_col = rating_cols[0]
            
            # Find name column
            name_cols = [col for col in df.columns if any(word in col.lower() for word in ['name', 'title', 'place', 'location'])]
            name_col = name_cols[0] if name_cols else df.columns[0]
            
            # Get top recommendations
            top_places = df.nlargest(10, rating_col)
            
            for idx, (i, row) in enumerate(top_places.iterrows()):
                place_name = row[name_col]
                rating_value = row[rating_col]
                
                # Color based on rating
                if rating_value >= 4.5:
                    emoji = "🌟"
                elif rating_value >= 4.0:
                    emoji = "⭐"
                else:
                    emoji = "📍"
                
                st.markdown(f"""
                <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                            padding: 1rem; border-radius: 10px; margin: 0.5rem 0; color: white;'>
                    <h3>{emoji} #{idx+1}: {place_name}</h3>
                    <p>⭐ {rating_col}: {rating_value:.2f}/5.0</p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No rating column found. Showing first 5 records as sample recommendations:")
            for idx, (i, row) in enumerate(df.head(5).iterrows()):
                first_col = df.columns[0]
                st.write(f"**{idx+1}.** {row[first_col]}")
        
        # Data visualization
        st.subheader(f"📊 Data Visualization - {file.name}")
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if len(numeric_cols) >= 1:
            col1, col2 = st.columns(2)
            with col1:
                st.bar_chart(df[numeric_cols[0]].head(20))
            if len(numeric_cols) >= 2:
                with col2:
                    st.line_chart(df[numeric_cols[1]].head(20))
    
    # If multiple files, combine them
    if len(uploaded_files) > 1:
        st.markdown("---")
        st.subheader("🔄 Combined Analysis from All Files")
        
        all_dfs = []
        for file in uploaded_files:
            df = pd.read_csv(file)
            all_dfs.append(df)
        
        combined_df = pd.concat(all_dfs, ignore_index=True)
        st.write(f"**Total records across all files:** {len(combined_df)}")
        st.write(f"**Total columns:** {len(combined_df.columns)}")
        
        # Show sample of combined data
        with st.expander("View Combined Data Sample"):
            st.dataframe(combined_df.head(20))
        
else:
    # No files uploaded - show instructions
    st.info("""
    ### 📝 Welcome to AI Travel & Food Recommender!
    
    ### How to use this app:
    1. **Upload your CSV files** using the sidebar on the left
    2. The app will automatically analyze your data
    3. Get smart recommendations based on ratings
    
    ### Sample CSV format:
    ```csv
    place_name,place_type,city,rating,reviews,price_level
    Central Park,park,New York,4.8,15000,0
    Eiffel Tower,landmark,Paris,4.9,50000,3
    Sushi Master,restaurant,Tokyo,4.7,3200,2
    Cafe Paris,cafe,Paris,4.6,2800,2
    Beach Resort,beach,Bali,4.9,10000,4