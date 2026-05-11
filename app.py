import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(page_title="AI Recommender", layout="wide")

st.title("🌍 AI Travel & Food Recommender System")
st.markdown("---")

# Create data folder if it doesn't exist
Path("data").mkdir(exist_ok=True)

st.sidebar.header("📁 Data Status")

# Check for CSV files
data_folder = Path("data")
csv_files = list(data_folder.glob("*.csv"))

if csv_files:
    st.sidebar.success(f"✅ Found {len(csv_files)} CSV files")
    
    # Load first CSV file
    df = pd.read_csv(csv_files[0])
    
    st.subheader("📊 Dataset Overview")
    st.write(f"**Rows:** {len(df)}")
    st.write(f"**Columns:** {len(df.columns)}")
    
    st.subheader("🔍 Data Preview")
    st.dataframe(df.head(10))
    
    st.subheader("📋 Column Information")
    st.write(pd.DataFrame({
        'Column Name': df.columns,
        'Data Type': df.dtypes.values,
        'Non-Null Count': df.count().values
    }))
    
    # Simple recommendation
    st.subheader("🎯 Quick Recommendations")
    
    # Try to find rating column
    rating_cols = [col for col in df.columns if 'rating' in col.lower() or 'score' in col.lower()]
    
    if rating_cols:
        rating_col = rating_cols[0]
        top_places = df.nlargest(10, rating_col)
        
        st.write(f"Top 10 places by {rating_col}:")
        for i, row in top_places.iterrows():
            # Try to find name column
            name_col = [col for col in df.columns if 'name' in col.lower() or 'title' in col.lower()]
            place_name = row[name_col[0]] if name_col else f"Item {i}"
            
            st.write(f"**{i+1}.** {place_name} - {rating_col}: {row[rating_col]:.2f}")
    else:
        st.info("No rating column found. Showing first 10 records:")
        st.dataframe(df.head(10))
        
else:
    st.sidebar.warning("⚠️ No CSV files found")
    st.info("""
    ### How to add your data:
    1. Create a folder called **'data'** in the same location as this app
    2. Copy your CSV files into the **'data'** folder
    3. Refresh this page
    
    **Current location:** `{}`
    """.format(Path.cwd()))
    
    # Show folder structure
    st.code("""
    Your project folder should look like:
    📁 ai_recommender_project/
    ├── 📁 data/          ← PUT YOUR CSV FILES HERE
    │   ├── places.csv
    │   ├── reviews.csv
    │   └── ...
    ├── 📁 venv/
    └── app.py
    """)

st.markdown("---")
st.markdown("✅ **App is ready!** Add your CSV files to the 'data' folder and refresh.")