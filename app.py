import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import io

st.set_page_config(page_title="AI Travel & Food Recommender", layout="wide")

st.title("🌍 AI Travel & Food Recommender System")
st.markdown("---")

# File uploader for cloud deployment
st.sidebar.header("📁 Upload Your Data")

uploaded_files = st.sidebar.file_uploader(
    "Upload CSV files", 
    type=['csv'], 
    accept_multiple_files=True,
    help="Upload one or more CSV files with your places, restaurants, cafes data"
)

if uploaded_files:
    st.sidebar.success(f"✅ {len(uploaded_files)} file(s) uploaded")
    
    # Process each uploaded file
    all_data = []
    for file in uploaded_files:
        df = pd.read_csv(file)
        all_data.append(df)
        st.subheader(f"📄 {file.name}")
        st.write(f"**Rows:** {len(df)} | **Columns:** {len(df.columns)}")
        st.dataframe(df.head())
        
        # Show column info
        with st.expander(f"View columns in {file.name}"):
            st.write(list(df.columns))
    
    # Combine all data if multiple files
    if len(all_data) > 1:
        combined_df = pd.concat(all_data, ignore_index=True)
        st.info(f"✅ Combined {len(uploaded_files)} files into {len(combined_df)} total records")
        
        # Show combined statistics
        st.subheader("📊 Combined Data Overview")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Records", len(combined_df))
        with col2:
            st.metric("Total Columns", len(combined_df.columns))
        with col3:
            st.metric("File Types", len(uploaded_files))
    
    # Simple recommendation based on ratings
    st.subheader("🎯 Smart Recommendations")
    
    # Try to find rating columns
    rating_cols = []
    for col in df.columns:
        if any(word in col.lower() for word in ['rating', 'score', 'stars']):
            rating_cols.append(col)
    
    if rating_cols:
        rating_col = rating_cols[0]
        st.write(f"**Using '{rating_col}' for recommendations**")
        
        # Get top recommendations
        top_places = df.nlargest(10, rating_col)
        
        # Find name column
        name_col = None
        for col in df.columns:
            if any(word in col.lower() for word in ['name', 'title', 'place']):
                name_col = col
                break
        
        for i, row in top_places.iterrows():
            place_name = row[name_col] if name_col else f"Item {i}"
            with st.container():
                st.markdown(f"""
                <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                            padding: 1rem; border-radius: 10px; margin: 0.5rem 0; color: white;'>
                    <h3>🌟 Top #{list(top_places.index).index(i) + 1}: {place_name}</h3>
                    <p>⭐ {rating_col}: {row[rating_col]:.2f}/5.0</p>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("No rating column found. Showing sample recommendations based on first column:")
        for i, row in df.head(5).iterrows():
            first_col = df.columns[0]
            st.write(f"**{i+1}.** {row[first_col]}")
    
    # Data visualization
    st.subheader("📈 Data Visualization")
    if len(df.columns) >= 2:
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if len(numeric_cols) >= 2:
            col1, col2 = st.columns(2)
            with col1:
                st.bar_chart(df[numeric_cols[0]].head(20))
            with col2:
                st.line_chart(df[numeric_cols[1]].head(20))
    
else:
    # No files uploaded
    st.info("""
    ### 📝 How to use this app:
    
    1. **Upload your CSV files** using the sidebar on the left
    2. The AI will analyze your data
    3. Get smart recommendations based on ratings
    
    ### Sample CSV format:
    ```csv
    place_name,place_type,city,rating,reviews
    Central Park,park,New York,4.8,15000
    Eiffel Tower,landmark,Paris,4.9,50000
    Sushi Master,restaurant,Tokyo,4.7,3200
