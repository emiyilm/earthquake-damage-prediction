import streamlit as st
import pandas as pd
import sys
import os
import altair as alt

# --- PATH SETUP ---
# This ensures we can import from the 'src' folder
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

# --- IMPORTS ---
try:
    from src.predict import make_prediction
    from src.preprocess import get_display_options
except ImportError as e:
    st.error(f"⚠️ Project Setup Error: {e}")
    st.stop()

# --- PAGE CONFIG ---
st.set_page_config(page_title="Earthquake Damage Predictor", page_icon="🏚️", layout="wide")

st.title("🏚️ Earthquake Damage Prediction")
st.markdown("Predict damage grades based on building characteristics (Dataset: 2015 Gorkha Earthquake).")

# --- SIDEBAR INPUTS ---
with st.sidebar:
    st.header("Building Details")
    
    with st.form("input_form"):
        # 1. Numeric Inputs
        age = st.slider("Building Age (Years)", 0, 100, 15)
        floors = st.number_input("Number of Floors", min_value=1, max_value=9, value=2)
        area = st.slider("Plinth Area (sq. ft %)", 0, 100, 20)
        
        st.markdown("---")
        
        # 2. Categorical Inputs (Using the Helper File)
        options = get_display_options()
        
        foundation_label = st.selectbox("Foundation Type", options['foundation'].keys())
        roof_label = st.selectbox("Roof Type", options['roof'].keys())
        ground_label = st.selectbox("Ground Floor Type", options['ground'].keys())
        
        submitted = st.form_submit_button("Predict Damage Grade", use_container_width=True)

# --- MAIN PAGE TABS ---
tab1, tab2, tab3 = st.tabs(["📊 Prediction", "📈 Building Profile", "ℹ️ About"])

# --- TAB 1: PREDICTION ---
with tab1:
    if submitted:
        # Convert User-Friendly Labels back to Dataset Codes
        input_data = {
            'age': age,
            'count_floors_pre_eq': floors,
            'area_percentage': area,
            'foundation_type': options['foundation'][foundation_label],
            'roof_type': options['roof'][roof_label],
            'ground_floor_type': options['ground'][ground_label]
        }
        
        # Make Prediction
        with st.spinner("Processing LightGBM model..."):
            grade = make_prediction(pd.DataFrame([input_data]))

            # Error Handling
            if isinstance(grade, str) and "Error" in grade:
                 st.error(f"**Prediction Failed:**\n{grade}")
                 st.warning("Ensure you have installed lightgbm: `pip install lightgbm`")
            else:
                st.divider()
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    # Dynamic Color based on result (5-Grade Scale)
                    if grade >= 4:
                        st.error(f"## Grade {grade}\n**Severe Destruction**")
                    elif grade == 3:
                        st.warning(f"## Grade {grade}\n**Heavy Damage**")
                    else:
                        st.success(f"## Grade {grade}\n**Low/Moderate Damage**")
                
                with col2:
                    st.info("""
                    **Grade Scale (G1-G5):**
                    * **G1:** No damage.
                    * **G2:** Minor cracks.
                    * **G3:** Moderate structural damage.
                    * **G4:** Severe structural failure.
                    * **G5:** Total collapse.
                    """)
    else:
        st.info("👈 Please define the building parameters in the sidebar to start.")

# --- TAB 2: VISUALS ---
with tab2:
    st.subheader("Building Characteristics Profile")
    if submitted:
        # Create a DataFrame for the chart
        chart_data = pd.DataFrame({
            'Metric': ['Age (Years)', 'Floors (x10)', 'Area (%)'],
            'Value': [age, floors * 10, area] 
        })
        
        chart = alt.Chart(chart_data).mark_bar().encode(
            x='Metric',
            y='Value',
            color=alt.Color('Metric', legend=None),
            tooltip=['Metric', 'Value']
        ).properties(height=400)
        
        st.altair_chart(chart, use_container_width=True)
        st.caption("*Note: Floor count is multiplied by 10 for better visibility on the graph.")
    else:
        st.write("Submit the form in the sidebar to see the visual profile.")

# --- TAB 3: ABOUT ---
with tab3:
    st.markdown("""
    ### About this Tool
    This application predicts the structural damage grade of a building caused by an earthquake.
    It is trained using **LightGBM** on the **2015 Gorkha Earthquake** dataset.
    
    #### The Data Codes
    The model uses specific codes to represent materials:
    * **Foundation:** `r` (Mud Mortar-Stone), `w` (Bamboo), `i` (RC), etc.
    * **Roof:** `n` (Bamboo/Timber-Light), `q` (Bamboo/Timber-Heavy), `x` (RC).
    * **Ground Floor:** `f` (Mud), `v` (RC), `x` (Brick/Stone).
    
    #### Credits
    * **Dataset:** DrivenData / Kaggle (Arashnic)
    * **Model:** LightGBM Gradient Boosting Machine
    """)