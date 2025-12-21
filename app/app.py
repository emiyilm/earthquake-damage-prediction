import streamlit as st
import pandas as pd
import sys
import os
import altair as alt

# --- PATH SETUP ---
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
st.set_page_config(
    page_title="Earthquake Damage Predictor",
    page_icon="🏚️",
    layout="wide"
)

st.title("🏚️ Earthquake Damage Prediction")
st.markdown(
    "Predict building damage level using a **LightGBM model** trained on the "
    "**2015 Gorkha Earthquake** dataset."
)

# --- SIDEBAR INPUTS ---
with st.sidebar:
    st.header("Building Details")

    with st.form("input_form"):
        age = st.slider("Building Age (Years)", 0, 100, 15)
        floors = st.number_input("Number of Floors", min_value=1, max_value=9, value=2)

        # UPDATED: clarify meaning
        area = st.slider("Plinth Area (Relative Size)", 100, 3000, 500)

        st.markdown("---")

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
        input_data = {
            'age': age,
            'count_floors_pre_eq': floors,
            'plinth_area_sq_ft': area,   # UPDATED
            'foundation_type': options['foundation'][foundation_label],
            'roof_type': options['roof'][roof_label],
            'ground_floor_type': options['ground'][ground_label]
        }

        with st.spinner("Running LightGBM model..."):
            grade = make_prediction(pd.DataFrame([input_data]))

            if isinstance(grade, str):
                st.error(grade)
            else:
                st.divider()
                col1, col2 = st.columns([1, 2])

                with col1:
                    if grade == 3:
                        st.error(f"## Grade {grade}\n**Severe Damage**")
                    elif grade == 2:
                        st.warning(f"## Grade {grade}\n**Moderate Damage**")
                    else:
                        st.success(f"## Grade {grade}\n**Low Damage**")

                with col2:
                    st.info("""
                    **Damage Grade Scale (G1–G3):**
                    * **G1:** Low or no structural damage
                    * **G2:** Moderate structural damage
                    * **G3:** Severe structural damage / near collapse
                    """)

    else:
        st.info("👈 Please enter building details in the sidebar.")

# --- TAB 2: VISUALS ---
with tab2:
    st.subheader("Building Characteristics Profile")

    if submitted:
        chart_data = pd.DataFrame({
            'Metric': ['Age (Years)', 'Floors (x10)', 'Area (scaled)'],
            'Value': [age, floors * 10, area / 10]
        })

        chart = alt.Chart(chart_data).mark_bar().encode(
            x='Metric',
            y='Value',
            color=alt.Color('Metric', legend=None),
            tooltip=['Metric', 'Value']
        ).properties(height=400)

        st.altair_chart(chart, use_container_width=True)
    else:
        st.write("Submit the form to view building characteristics.")

# --- TAB 3: ABOUT ---
with tab3:
    st.markdown("""
    ### About this Tool
    This application predicts earthquake-induced building damage using a
    **LightGBM classification model**.

    #### Model Details
    * **Training data:** 2015 Gorkha (Nepal) Earthquake
    * **Output:** 3-class damage grade (Low / Medium / Severe)
    * **Features:** Building age, size, floors, and structural properties

    #### Notes
    This tool is intended for **educational and research purposes only**.
    Predictions are not a substitute for professional structural assessment.
    """)
