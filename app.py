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
    
    for file in uploaded_files:
        # Try different encodings
        encodings = ['utf-8', 'latin1', 'iso-8859-1', 'cp1252', 'utf-16']
        df = None
        
        for encoding in encodings:
            try:
                file.seek(0)  # Reset file pointer to beginning
                df = pd.read_csv(file, encoding=encoding)
                st.sidebar.info(f"📝 {file.name} loaded with {encoding} encoding")
                break
            except (UnicodeDecodeError, UnicodeError):
                continue
        
        if df is None:
            st.error(f"❌ Could not read {file.name}. Please check the file format.")
            continue
        
        st.subheader(f"📄 {file.name}")
        st.write(f"**Rows:** {len(df)} | **Columns:** {len(df.columns)}")
        st.dataframe(df.head(10))
        
        with st.expander(f"📋 Column Information for {file.name}"):
            col_info = pd.DataFrame({
                'Column Name': df.columns,
                'Data Type': df.dtypes.values,
                'Non-Null Count': df.count().values,
            })
            st.dataframe(col_info)
        
        st.subheader(f"🎯 Recommendations from {file.name}")
        
        rating_cols = [col for col in df.columns if any(word in col.lower() for word in ['rating', 'score', 'stars'])]
        
        if rating_cols:
            rating_col = rating_cols[0]
            name_cols = [col for col in df.columns if any(word in col.lower() for word in ['name', 'title', 'place'])]
            name_col = name_cols[0] if name_cols else df.columns[0]
            
            top_places = df.nlargest(10, rating_col)
            
            for idx, (i, row) in enumerate(top_places.iterrows()):
                place_name = row[name_col]
                rating_value = row[rating_col]
                st.markdown(f"""
                <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                            padding: 1rem; border-radius: 10px; margin: 0.5rem 0; color: white;'>
                    <h3>🌟 #{idx+1}: {place_name}</h3>
                    <p>⭐ {rating_col}: {rating_value:.2f}/5.0</p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No rating column found. Showing first 5 records:")
            for idx, (i, row) in enumerate(df.head(5).iterrows()):
                st.write(f"**{idx+1}.** {row[df.columns[0]]}")
else:
    st.info("""
    ### 📝 How to use this app:
    1. **Upload your CSV files** using the sidebar on the left
    2. The app will analyze your data
    3. Get smart recommendations
    
    ### Sample CSV format:
    ```csv
    place_name,place_type,city,rating,reviews
    Central Park,park,New York,4.8,15000
    Eiffel Tower,landmark,Paris,4.9,50000
    ```
    """)
