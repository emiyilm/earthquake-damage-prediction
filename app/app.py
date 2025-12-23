import streamlit as st
import pandas as pd
import sys
import os
import base64
import altair as alt

# ==========================================
# PATH SETUP
# ==========================================
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

# ==========================================
# IMPORTS
# ==========================================
try:
    from src.predict import make_prediction
    from src.preprocess import get_display_options
except ImportError as e:
    st.error(f"⚠️ Proje Kurulum Hatası: {e}")
    st.stop()

# ==========================================
# PAGE CONFIG
# ==========================================
st.set_page_config(
    page_title="eQuakeDamage",
    page_icon="🏚️",
    layout="wide"
)

# ==========================================
# UTILS
# ==========================================
def get_img_as_base64(path):
    try:
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    except:
        return None

# ==========================================
# STYLING
# ==========================================
icon_path = os.path.join(current_dir, "icon.png")
bg_path = os.path.join(current_dir, "background.png")

icon_base64 = get_img_as_base64(icon_path)
bg_base64 = get_img_as_base64(bg_path)

bg_css = ""


if bg_base64:
    bg_css = f"""
    .stApp {{
        background-image: url("data:image/png;base64,{bg_base64}");
        background-size: cover;
        background-attachment: fixed;
    }}
    """

icon_html = (
    f'<img src="data:image/png;base64,{icon_base64}" width="55" style="border: 2px solid #FFFFFFCC; border-radius: 50%; box-shadow: 0 0 15px #1470b3; padding: 5px; background-color: #042447; vertical-align: middle; margin-right: 15px;">'
    if icon_base64
    else "🏚️"
)

st.markdown(
    f"""
    <style>
        {bg_css}
        .glow {{
            color: white;
            text-shadow: 0 0 5px #1470b3, 0 0 20px #1470b3;
        }}
    </style>

    # {icon_html} <span class="glow">eQuakeDamage</span>
    """,
    unsafe_allow_html=True
)

st.markdown("### Deprem Hasar Tahmin Sistemi (LightGBM)")

# ==========================================
# SIDEBAR INPUTS
# ==========================================
with st.sidebar:
    st.header("🏗️ Bina Bilgileri")

    with st.form("input_form"):
        age = st.slider("Bina Yaşı (Yıl)", 0, 100, 15)
        floors = st.number_input("Kat Sayısı", 1, 9, 2)
        area_m2 = st.slider("Taban Alanı (m²)", 20, 500, 80)


        st.divider()

        options = get_display_options()

        foundation = st.selectbox("Temel Türü", options["foundation"].keys())
        roof = st.selectbox("Çatı Türü", options["roof"].keys())
        ground = st.selectbox("Zemin Kat Türü", options["ground"].keys())

        st.divider()

        st.header("🌍 Deprem Parametreleri")

        magnitude = st.slider("Deprem Büyüklüğü (Mw)", 5.0, 9.0, 7.0, 0.1)
        distance = st.slider("Merkeze Uzaklık (km)", 1, 100, 20)

        submitted = st.form_submit_button("Hasar Tahmini Yap", use_container_width=True)

# ==========================================
# MAIN TABS
# ==========================================
tab1, tab2, tab3 = st.tabs(["📊 Tahmin", "📈 Profil", "ℹ️ Hakkında"])

# ==========================================
# TAB 1: PREDICTION
# ==========================================
with tab1:
    if not submitted:
        st.info("🡰 Tahmin yapmak için sol menüyü doldurun.")
    else:
        # --- Physics-based intensity ---
        shaking_intensity = magnitude / (distance + 10)
        # m² → ft² dönüşümü (MODEL İÇİN)
        area_sq_ft = area_m2 * 10.7639


        # --- Model input (MUST MATCH TRAINING) ---
        input_data = pd.DataFrame([{
            "age_building": age,
            "count_floors_pre_eq": floors,
            "plinth_area_sq_ft": area_sq_ft,
            "foundation_type": options["foundation"][foundation],
            "roof_type": options["roof"][roof],
            "ground_floor_type": options["ground"][ground],
            "shaking_intensity": shaking_intensity
        }])

        with st.spinner("Model çalışıyor..."):
            result = make_prediction(input_data)

        if isinstance(result, str):
            st.error(result)
        else:
            st.divider()

            if result == 2:
                st.error("## 🔴 Yüksek Hasar")
                st.markdown("**Ağır yapısal hasar / çökme riski**")
            elif result == 1:
                st.warning("## 🟠 Orta Hasar")
                st.markdown("**Onarılabilir yapısal hasar**")
            else:
                st.success("## 🟢 Düşük Hasar")
                st.markdown("**Hafif veya ihmal edilebilir hasar**")

            st.caption(
                f"Shaking Intensity = Mw {magnitude} / (Distance {distance} + 10)"
            )

# ==========================================
# TAB 2: VISUAL PROFILE
# ==========================================
with tab2:
    if not submitted:
        # Use the same custom arrow or st.info here
        st.info("👈 Tahmin yaptıktan sonra grafikler görüntülenir.")
    else:
        # Create 2 columns for side-by-side graphs
        col_graph1, col_graph2 = st.columns(2)

        # --- GRAPH 1: BUILDING PROFILE (Existing) ---
        with col_graph1:
            st.subheader("🏠 Bina Profili")
            df_building = pd.DataFrame({
                "Özellik": ["Bina Yaşı", "Kat Sayısı", "Taban Alanı (100m²)"], 
                # Dividing area by 100 helps the bars look balanced next to age/floors
                "Değer": [age, floors, area_m2 / 100] 
            })

            chart_building = alt.Chart(df_building).mark_bar(color='#4c78a8').encode(
                x=alt.X('Özellik', sort=None),
                y='Değer',
                tooltip=["Özellik", "Değer"]
            ).properties(height=300)
            
            st.altair_chart(chart_building, use_container_width=True)

        # --- GRAPH 2: EARTHQUAKE PROFILE (New) ---
        with col_graph2:
            st.subheader("Deprem Parametreleri")
            
            # We scale Intensity by 10 just to make it visible next to Magnitude
            # (e.g. 0.45g becomes 4.5 on the chart)
            df_quake = pd.DataFrame({
                "Parametre": ["Büyüklük (Mw)", "Şiddet (PGA x10)"],
                "Değer": [magnitude, shaking_intensity * 10]
            })

            chart_quake = alt.Chart(df_quake).mark_bar(color='#e45756').encode(
                x=alt.X('Parametre', sort=None),
                y='Değer',
                tooltip=["Parametre", alt.Tooltip("Değer", format=".2f")]
            ).properties(height=300)

            st.altair_chart(chart_quake, use_container_width=True)
            
            # Optional: Add a caption explaining the scaling
            st.caption("*Not: Şiddet (PGA) grafikte görünmesi için 10 ile çarpılmıştır.*")

# ==========================================
# TAB 3: ABOUT
# ==========================================
with tab3:
    st.markdown("""
    ### 📌 Hakkında
    Bu uygulama, **2015 Nepal (Gorkha) Depremi** verileriyle eğitilmiş
    **LightGBM tabanlı bir makine öğrenmesi modeli** kullanarak,
    bina özelliklerine göre **deprem hasar seviyesini** tahmin eder.

    #### 📋 Model Özellikleri
    - Fizik tabanlı **shaking intensity** girdisi
    - Veri sızıntısı yok
    - 3 sınıflı hasar tahmini:
        - 🟢 Düşük
        - 🟠 Orta
        - 🔴 Yüksek

    #### ⚠ Uyarı
    Bu sistem **karar destek amaçlıdır**, mühendislik raporu yerine geçmez.
    """)

