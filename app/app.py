import streamlit as st
import pandas as pd
import sys
import os
import altair as alt
import base64

# --- PATH SETUP ---
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

# --- IMPORTS ---
try:
    from src.predict import make_prediction
    from src.preprocess import get_display_options
except ImportError as e:
    st.error(f"⚠️ Proje Kurulum Hatası: {e}")
    st.stop()

# --- PAGE CONFIG ---
st.set_page_config(page_title="eQuakeDamage", page_icon="🏚️", layout="wide")

def get_img_as_base64(file_path):
    """
    Converts a local image file to a base64 string so it can be shown in HTML.
    """
    try:
        with open(file_path, "rb") as f:
            data = f.read()
        return base64.b64encode(data).decode()
    except FileNotFoundError:
        return None


# ==========================================
# 🏗️ APP LOGIC
# ==========================================
icon_path = os.path.join(current_dir, "icon.png")
icon_base64 = get_img_as_base64(icon_path)

bg_path = os.path.join(current_dir, "background.png")
bg_base64 = get_img_as_base64(bg_path)

bg_css = ""
if bg_base64:
    # UPDATED: Changed mime type to image/png
    bg_css = f"""
    .stApp {{
        background-image: url("data:image/png;base64,{bg_base64}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}

    """
if icon_base64:
    # If local file exists, use it
    icon_html = f'<img src="data:image/png;base64,{icon_base64}" width="60" style="vertical-align: -10px; margin-right: 10px; border: 2px solid #ffffff; border-radius: 70%; padding: 5px; filter: drop-shadow(0 0 4px #1470b3) drop-shadow(0 0 15px #1470b3);">'
else:
    # Fallback to online URL if file is missing
    icon_html = '<img src="https://cdn-icons-png.flaticon.com/512/2647/2647313.png" width="45" style="vertical-align: -5px;">'

st.markdown(
    f"""
    <style>

        {bg_css}

    .glow-text {{
        color: #ffffff;
        text-shadow: 
            0 0 2px #fff,
            0 0 5px #1470b3, 
            0 0 10px #a1bccf, 
            0 0 30px #1470b3;
    }}
    </style>
    
    # {icon_html} <span class="glow-text">eQuakeDamage</span>
    """, 
    unsafe_allow_html=True
)

st.header("Deprem Hasar Tespit Modeli")
st.markdown("**Bina özelliklerine göre hasar seviyelerini tahmin eder**")

# --- SIDEBAR INPUTS ---
with st.sidebar:
    st.header("Bina Detayları")
    
    with st.form("input_form"):
        # 1. Numeric Inputs
        age = st.slider("Bina Yaşı (Yıl)", 0, 100, 15)
        floors = st.number_input("Kat Sayısı", min_value=1, max_value=9, value=2)
        area = st.slider("Taban Alanı (%)", 0, 100, 20)
        
        st.markdown("---")
        
        # 2. Categorical Inputs
        options = get_display_options()
        
        foundation_label = st.selectbox("Temel Türü", options['foundation'].keys())
        roof_label = st.selectbox("Çatı Türü", options['roof'].keys())
        ground_label = st.selectbox("Zemin Kat Türü", options['ground'].keys())
        
        submitted = st.form_submit_button("Hasar Seviyesini Tahmin Et", use_container_width=True)

# --- MAIN PAGE TABS ---
tab1, tab2, tab3 = st.tabs(["📊 Tahmin", "📈 Bina Profili", "ℹ️ Hakkında"])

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
        
        with st.spinner("Yapay Zeka Modeli Çalışıyor..."):
            grade = make_prediction(pd.DataFrame([input_data]))

            if isinstance(grade, str) and "Error" in grade:
                st.error(f"**Tahmin Başarısız Oldu:**\n{grade}")
                st.warning("lightgbm kütüphanesinin yüklü olduğundan emin olun: `pip install lightgbm`")
            else:
                st.divider()
                col1, col2 = st.columns([1, 2])

                with col1:
                    if grade >= 4:
                        st.error(f"## Derece {grade}\n**Ağır Yıkım**")
                    elif grade == 3:
                        st.warning(f"## Derece {grade}\n**Ciddi Hasar**")
                    else:
                        st.success(f"## Derece {grade}\n**Düşük/Orta Hasar**")
                
                with col2:
                    st.info("""
                    **Derece Ölçeği (G1-G5):**
                    * **G1:** Hasar yok.
                    * **G2:** Küçük çatlaklar.
                    * **G3:** Orta seviye yapısal hasar.
                    * **G4:** Ciddi yapısal çökme riski.
                    * **G5:** Tamamen yıkım.
                    """)

    else:
        st.info("👈 Lütfen başlamak için yan menüden bina özelliklerini giriniz.")

# --- TAB 2: VISUALS ---
with tab2:
    st.subheader("Bina Özellik Profili")
    if submitted:
        chart_data = pd.DataFrame({
            'Metrik': ['Yaş (Yıl)', 'Kat (x10)', 'Alan (%)'],
            'Değer': [age, floors * 10, area] 
        })

        chart = alt.Chart(chart_data).mark_bar().encode(
            x='Metrik',
            y='Değer',
            color=alt.Color('Metrik', legend=None),
            tooltip=['Metrik', 'Değer']
        ).properties(height=400)
        
        st.altair_chart(chart.interactive(), use_container_width=True)
        st.caption("*Not: Grafikte daha iyi görünebilmesi için kat sayısı 10 ile çarpılmıştır.")
    else:
        st.write("Profili görmek için formu gönderin.")

# --- TAB 3: ABOUT ---
with tab3:
    st.markdown("""
    ### Bu Araç Hakkında
    Bu uygulama, bir binanın deprem nedeniyle görebileceği yapısal hasar derecesini tahmin eder.
    **2015 Gorkha Depremi** veri seti üzerinde **LightGBM** kullanılarak eğitilmiştir.
    
    #### Veri Kodları
    * **Temel:** `r` (Çamur Harcı-Taş), `w` (Bambu), `i` (Betonarme), vb.
    * **Çatı:** `n` (Bambu/Kereste-Hafif), `q` (Bambu/Kereste-Ağır), `x` (Betonarme).
    * **Zemin Kat:** `f` (Çamur), `v` (Betonarme), `x` (Tuğla/Taş).
    """)