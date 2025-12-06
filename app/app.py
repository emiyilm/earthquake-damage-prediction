import streamlit as st
import pandas as pd
import sys
import os
import altair as alt # Library for making nice charts

# Path setup to access src
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

from src.predict import make_prediction
# Imports the helper function from the file you just created
from src.preprocess import get_display_options, format_input_for_model 

st.set_page_config(page_title="Earthquake Risk AI", page_icon="🏗️", layout="wide")

# --- HEADER ---
st.title("🏗️ Structural Integrity Predictor")
st.markdown("Use AI to assess earthquake damage risk for specific building types.")

# --- SIDEBAR (INPUTS) ---
with st.sidebar:
    st.header("Building Parameters")
    st.write("Adjust the sliders and options below to match the building.")
    
    with st.form("input_form"):
        # Numeric Inputs
        age = st.slider("Building Age (Years)", 0, 100, 15)
        floors = st.number_input("Number of Floors", min_value=1, max_value=20, value=2)
        area = st.slider("Footprint Area (%)", 0, 100, 20)
        
        st.markdown("---")
        
        # Categorical Inputs (User Friendly Text)
        # These come from your src/preprocess.py file!
        options = get_display_options()
        
        foundation = st.selectbox("Foundation Type", options['foundation'].keys())
        roof = st.selectbox("Roof Type", options['roof'].keys())
        ground = st.selectbox("Ground Floor Type", options['ground'].keys())
        
        submitted = st.form_submit_button("Analyze Risk", use_container_width=True)

# --- MAIN PAGE TABS ---
tab1, tab2, tab3 = st.tabs(["📊 Prediction", "📈 Data Visuals", "ℹ️ About"])

with tab1:
    if submitted:
        # 1. Translate User-Friendly text to Model Codes
        raw_input = {
            'age': age,
            'count_floors_pre_eq': floors,
            'area_percentage': area,
            'foundation_type': options['foundation'][foundation],
            'roof_type': options['roof'][roof],
            'ground_floor_type': options['ground'][ground]
        }
        
        df = pd.DataFrame([raw_input])
        
        with st.spinner("Analyzing structural vectors..."):
            grade = make_prediction(df)
        
        # Display Result with dynamic colors
        st.subheader("Risk Assessment")
        col_res1, col_res2 = st.columns([1, 3])
        
        with col_res1:
            if grade == 3:
                st.metric("Damage Grade", "High (3)", delta="-Critical", delta_color="inverse")
            elif grade == 2:
                st.metric("Damage Grade", "Medium (2)", delta="Warning", delta_color="off")
            else:
                st.metric("Damage Grade", "Low (1)", delta="Safe", delta_color="normal")
                
        with col_res2:
            st.info(f"Prediction based on {foundation} foundation and {age} year old structure.")

    else:
        st.info("👈 Please define the building in the sidebar to start.")

with tab2:
    st.subheader("Building Profile")
    if submitted:
        # Create a simple bar chart to visualize the building's metrics
        chart_data = pd.DataFrame({
            'Metric': ['Age', 'Floors', 'Area'],
            'Value': [age, floors*10, area] # Scaled floors for visibility
        })
        
        chart = alt.Chart(chart_data).mark_bar().encode(
            x='Metric',
            y='Value',
            color='Metric'
        )
        st.altair_chart(chart, use_container_width=True)
    else:
        st.write("Submit the form to see the building profile.")

with tab3:
    st.markdown("""
    ### About this Model
    This tool uses a **Random Forest Classifier** trained on the 2015 Nepal Earthquake dataset.
    
    **Damage Grades:**
    1.  **Low:** Minor cosmetic damage.
    2.  **Medium:** Structural damage, repairable.
    3.  **High:** Irreparable structural failure.
    """)