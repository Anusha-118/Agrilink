import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from PIL import Image
import io
import random
import time
import sys
import os

# ─── Path setup ───────────────────────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))

from data.constants import TRANSLATIONS, CROPS, VILLAGES, DISEASES, MARKET_DATA
from utils.helpers import (get_text, local_css, play_audio_button,
                           risk_badge, demand_badge, get_demand_color)
from models.ml_models import (predict_disease_risk, analyze_crop_image,
                              generate_mock_weather, predict_market_price)

# ─── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AGRILINK – Smart Farming Platform",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(local_css(), unsafe_allow_html=True)

# ─── Session state defaults ───────────────────────────────────────────────────
def init_state():
    defaults = {
        "logged_in": False,
        "mobile": "",
        "otp_sent": False,
        "otp_verified": False,
        "setup_done": False,
        "village": "",
        "selected_crops": [],
        "language": "en",
        "page": "login",
        "active_module": "module1",
        "selected_crop_detail": None,
        "mock_otp": "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# ─── Header ───────────────────────────────────────────────────────────────────
def render_header(show_nav=True):
    lang = st.session_state.language
    title = "🌾 AGRILINK" if lang == "en" else "🌾 అగ్రిలింక్"
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"""
        <div style="background:linear-gradient(135deg,#2d6a4f,#1b4332);padding:15px 20px;
             border-radius:16px;margin-bottom:15px;box-shadow:0 4px 15px rgba(0,0,0,0.2);">
            <span style="color:white;font-size:1.7rem;font-weight:700;">{title}</span>
            <span style="color:#95d5b2;font-size:0.9rem;display:block;margin-top:2px;">
                {'Smart Crop Monitoring & Market Intelligence' if lang=='en' else 'స్మార్ట్ పంట పర్యవేక్షణ & మార్కెట్ ఇంటెలిజెన్స్'}
            </span>
        </div>""", unsafe_allow_html=True)
    with col2:
        lang_choice = st.selectbox("", ["English", "తెలుగు"],
                                   index=0 if lang == "en" else 1,
                                   key="lang_select", label_visibility="collapsed")
        st.session_state.language = "en" if lang_choice == "English" else "te"

    if show_nav and st.session_state.logged_in and st.session_state.setup_done:
        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("🏠 " + get_text("home"), key="nav_home"):
                st.session_state.page = "home"
                st.rerun()
        with c2:
            if st.button("🌿 " + get_text("module1"), key="nav_m1"):
                st.session_state.page = "module1"
                st.rerun()
        with c3:
            if st.button("📊 " + get_text("module2"), key="nav_m2"):
                st.session_state.page = "module2"
                st.rerun()
        st.markdown("---")

# ─── MODULE 0: Login ──────────────────────────────────────────────────────────
def page_login():
    render_header(show_nav=False)
    lang = st.session_state.language

    st.markdown(f"""
    <div style="text-align:center;margin-bottom:20px;">
        <div style="font-size:4rem;">🌾</div>
        <h2 style="color:#1b4332;margin:0;">{get_text('login_title')}</h2>
        <p style="color:#555;">{'Empowering farmers with smart technology' if lang=='en' else 'స్మార్ట్ టెక్నాలజీతో రైతులను శక్తివంతం చేయడం'}</p>
    </div>""", unsafe_allow_html=True)

    with st.container():
        st.markdown('<div class="login-card">', unsafe_allow_html=True)

        mobile = st.text_input(
            get_text("mobile_label"),
            placeholder="10-digit mobile number",
            max_chars=10,
            key="mobile_input"
        )

        if not st.session_state.otp_sent:
            if st.button(get_text("send_otp"), key="send_otp_btn"):
                if len(mobile) == 10 and mobile.isdigit():
                    otp = str(random.randint(1000, 9999))
                    st.session_state.mock_otp = otp
                    st.session_state.otp_sent = True
                    st.session_state.mobile = mobile
                    st.success(f"✅ OTP sent to {mobile}. (Demo OTP: **{otp}**)")
                    st.rerun()
                else:
                    st.error("❌ Please enter a valid 10-digit mobile number.")
        else:
            st.success(f"📱 OTP sent to {st.session_state.mobile}")
            st.info(f"🔑 Demo OTP: **{st.session_state.mock_otp}**")
            otp_entered = st.text_input(get_text("otp_label"), max_chars=4, key="otp_input")

            if st.button(get_text("verify_otp"), key="verify_btn"):
                if otp_entered == st.session_state.mock_otp:
                    st.session_state.logged_in = True
                    st.session_state.page = "setup_village"
                    st.success(get_text("login_success"))
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("❌ Incorrect OTP. Please try again.")

            if st.button("🔄 Resend OTP", key="resend_btn"):
                st.session_state.otp_sent = False
                st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

# ─── MODULE 0: Village Setup ─────────────────────────────────────────────────
def page_setup_village():
    render_header(show_nav=False)
    lang = st.session_state.language

    st.markdown(f"""
    <div style="text-align:center;margin-bottom:25px;">
        <div style="font-size:3rem;">📍</div>
        <h2 style="color:#1b4332;">{get_text('select_village')}</h2>
        <p style="color:#666;">{'Tell us where you farm' if lang=='en' else 'మీరు వ్యవసాయం చేసే చోటు చెప్పండి'}</p>
    </div>""", unsafe_allow_html=True)

    village = st.selectbox(
        get_text("select_village"),
        VILLAGES,
        label_visibility="collapsed"
    )

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button(get_text("next"), key="village_next"):
        st.session_state.village = village
        st.session_state.page = "setup_crops"
        st.rerun()

# ─── MODULE 0: Crop Selection ─────────────────────────────────────────────────
def page_setup_crops():
    render_header(show_nav=False)
    lang = st.session_state.language

    st.markdown(f"""
    <div style="text-align:center;margin-bottom:15px;">
        <div style="font-size:3rem;">🌱</div>
        <h2 style="color:#1b4332;">{get_text('select_crop')}</h2>
        <p style="color:#666;">{get_text('crop_subtitle')}</p>
    </div>""", unsafe_allow_html=True)

    selected = st.session_state.selected_crops
    count = len(selected)
    st.markdown(f"""
    <div style="text-align:center;background:#e8f5e9;border-radius:12px;padding:10px;
         margin-bottom:15px;font-weight:600;color:#2d6a4f;">
        {count}/8 {get_text('selected')}
    </div>""", unsafe_allow_html=True)

    st.progress(count / 8)

    # Display crops in 3-column grid
    cols = st.columns(3)
    for i, crop in enumerate(CROPS):
        cname = crop["name"]
        display = crop["te"] if lang == "te" else cname
        is_selected = cname in selected

        with cols[i % 3]:
            btn_label = f"{'✅ ' if is_selected else ''}{crop['emoji']}\n{display}"
            btn_style = "selected" if is_selected else ""
            
            st.markdown(f"""
            <div class="crop-item {'selected' if is_selected else ''}" style="margin-bottom:5px;">
                <span class="crop-emoji">{crop['emoji']}</span>
                <div class="crop-name">{display}</div>
                {'<span style="color:#2d6a4f;font-size:1.2rem;">✓</span>' if is_selected else ''}
            </div>""", unsafe_allow_html=True)

            btn_key = f"crop_btn_{cname}"
            action = "✅ Remove" if is_selected else "➕ Add"
            if st.button(f"{action} {display}", key=btn_key):
                if is_selected:
                    st.session_state.selected_crops.remove(cname)
                elif len(st.session_state.selected_crops) < 8:
                    st.session_state.selected_crops.append(cname)
                else:
                    st.warning("Maximum 8 crops allowed!")
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button(get_text("next"), key="crop_next"):
        if len(st.session_state.selected_crops) == 0:
            st.error("Please select at least 1 crop.")
        else:
            st.session_state.setup_done = True
            st.session_state.page = "home"
            st.rerun()

# ─── Home Page ────────────────────────────────────────────────────────────────
def page_home():
    render_header()
    lang = st.session_state.language
    village = st.session_state.village
    crops = st.session_state.selected_crops

    st.markdown(f"""
    <div class="info-card">
        <h3 style="margin:0;color:#1b4332;">👋 {'Welcome, Farmer!' if lang=='en' else 'స్వాగతం, రైతు!'}</h3>
        <p style="margin:5px 0 0;color:#555;">📍 {village} &nbsp;|&nbsp; 📱 {st.session_state.mobile}</p>
    </div>""", unsafe_allow_html=True)

    # Quick weather summary for home village
    weather = generate_mock_weather(village)
    today = weather[4]

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size:1.5rem;">🌡️</div>
            <div class="metric-value">{today['temp']}°C</div>
            <div class="metric-label">{get_text('temperature')}</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size:1.5rem;">💧</div>
            <div class="metric-value">{today['humidity']}%</div>
            <div class="metric-label">{get_text('humidity')}</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        cond_icon = "🌧️" if today['condition']=="Rainy" else ("☁️" if today['condition']=="Cloudy" else "☀️")
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size:1.5rem;">{cond_icon}</div>
            <div class="metric-value" style="font-size:1.2rem;">{today['condition']}</div>
            <div class="metric-label">{'Today' if lang=='en' else 'ఈరోజు'}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f"<div class='section-title'>🌱 {'Your Crops' if lang=='en' else 'మీ పంటలు'}</div>", unsafe_allow_html=True)

    crop_cols = st.columns(min(len(crops), 4))
    for i, crop_name in enumerate(crops):
        crop_data = next((c for c in CROPS if c["name"] == crop_name), None)
        if crop_data:
            with crop_cols[i % len(crop_cols)]:
                display = crop_data["te"] if lang == "te" else crop_name
                if st.button(f"{crop_data['emoji']} {display}", key=f"home_crop_{i}"):
                    st.session_state.selected_crop_detail = crop_name
                    st.session_state.page = "module1"
                    st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        if st.button(f"🌿 {get_text('module1')}", key="home_m1"):
            st.session_state.page = "module1"
            st.rerun()
    with c2:
        if st.button(f"📊 {get_text('module2')}", key="home_m2"):
            st.session_state.page = "module2"
            st.rerun()

    if st.button(f"🚪 {get_text('logout')}", key="logout_btn"):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        init_state()
        st.rerun()

# ─── MODULE 1: Crop Health ────────────────────────────────────────────────────
def page_module1():
    render_header()
    lang = st.session_state.language
    village = st.session_state.village
    crops = st.session_state.selected_crops

    st.markdown(f"<h2 style='color:#1b4332;'>🌿 {get_text('module1')}</h2>", unsafe_allow_html=True)

    # Crop selector
    crop_options = crops if crops else ["Rice"]
    default_idx = 0
    if st.session_state.selected_crop_detail in crop_options:
        default_idx = crop_options.index(st.session_state.selected_crop_detail)

    selected_crop = st.selectbox(
        "Select Crop" if lang == "en" else "పంట ఎంచుకోండి",
        crop_options, index=default_idx
    )
    st.session_state.selected_crop_detail = selected_crop

    crop_data = next((c for c in CROPS if c["name"] == selected_crop), CROPS[0])
    crop_display = crop_data["te"] if lang == "te" else selected_crop

    tabs = st.tabs([
        f"📊 {'Dashboard' if lang=='en' else 'డాష్‌బోర్డ్'}",
        f"🌦 {'Weather' if lang=='en' else 'వాతావరణం'}",
        f"🦠 {get_text('disease_prediction')}",
        f"📷 {'Image Detection' if lang=='en' else 'చిత్ర గుర్తింపు'}",
        f"💊 {get_text('pesticide_rec')}",
    ])

    # ── TAB 1: Dashboard ──────────────────────────────────────────────────────
    with tabs[0]:
        weather = generate_mock_weather(village)
        today = weather[4]
        growth_stages = [get_text(s) for s in ["vegetative","flowering","fruiting","harvesting"]]
        stage = random.choice(growth_stages)
        soil_conditions = [get_text(s) for s in ["good","moderate","poor"]]
        soil = soil_conditions[0]

        st.markdown(f"""
        <div class="info-card">
            <h3 style="color:#1b4332;margin:0;">{crop_data['emoji']} {crop_display}</h3>
            <p style="color:#555;margin:5px 0;">📍 {village}</p>
        </div>""", unsafe_allow_html=True)

        c1, c2, c3, c4 = st.columns(4)
        metrics = [
            ("🌡️", f"{today['temp']}°C", get_text("temperature")),
            ("💧", f"{today['humidity']}%", get_text("humidity")),
            ("🪨", soil, get_text("soil_condition")),
            ("🌱", stage, get_text("growth_stage")),
        ]
        for col, (icon, val, label) in zip([c1,c2,c3,c4], metrics):
            with col:
                st.markdown(f"""
                <div class="metric-card">
                    <div style="font-size:1.4rem;">{icon}</div>
                    <div class="metric-value" style="font-size:1.3rem;">{val}</div>
                    <div class="metric-label">{label}</div>
                </div>""", unsafe_allow_html=True)

        # Risk alert
        risk, proba = predict_disease_risk(today['temp'], today['humidity'])
        risk_color = {"High": "#FF4B4B", "Medium": "#FFA500", "Low": "#2ecc71"}[risk]
        risk_msg = {
            "High": ("⚠️ High Disease Risk! Take preventive action immediately.",
                     "⚠️ అధిక వ్యాధి ప్రమాదం! వెంటనే నివారణ చర్యలు తీసుకోండి."),
            "Medium": ("🔔 Moderate Risk. Monitor crops closely.",
                       "🔔 మధ్యస్థ ప్రమాదం. పంటలను నిశితంగా పర్యవేక్షించండి."),
            "Low": ("✅ Low Risk. Conditions are favourable.",
                    "✅ తక్కువ ప్రమాదం. పరిస్థితులు అనుకూలంగా ఉన్నాయి."),
        }
        msg = risk_msg[risk][1 if lang=="te" else 0]
        st.markdown(f"""
        <div style="background:{risk_color}22;border-left:4px solid {risk_color};
             border-radius:12px;padding:14px;margin-top:15px;">
            <b style="color:{risk_color};">{msg}</b>
        </div>""", unsafe_allow_html=True)

    # ── TAB 2: Weather ────────────────────────────────────────────────────────
    with tabs[1]:
        weather = generate_mock_weather(village)

        st.markdown(f"<div class='section-title'>🌤️ {get_text('past_weather')}</div>", unsafe_allow_html=True)
        past = weather[:5]
        cols = st.columns(5)
        for i, day in enumerate(past):
            icon = "🌧️" if day['condition']=="Rainy" else ("☁️" if day['condition']=="Cloudy" else "☀️")
            with cols[i]:
                st.markdown(f"""
                <div class="weather-badge">
                    <div class="weather-date">{day['date']}</div>
                    <div style="font-size:1.8rem;">{icon}</div>
                    <div class="weather-temp">{day['temp']}°C</div>
                    <div class="weather-hum">💧{day['humidity']}%</div>
                    <div class="weather-cond" style="color:#555;">{day['condition']}</div>
                </div>""", unsafe_allow_html=True)

        st.markdown(f"<div class='section-title' style='margin-top:20px;'>🔮 {get_text('forecast')}</div>", unsafe_allow_html=True)
        forecast = weather[5:]
        cols2 = st.columns(5)
        for i, day in enumerate(forecast):
            icon = "🌧️" if day['condition']=="Rainy" else ("☁️" if day['condition']=="Cloudy" else "☀️")
            with cols2[i]:
                st.markdown(f"""
                <div class="weather-badge" style="background:#e8f5e9;">
                    <div class="weather-date">{day['date']}</div>
                    <div style="font-size:1.8rem;">{icon}</div>
                    <div class="weather-temp">{day['temp']}°C</div>
                    <div class="weather-hum">💧{day['humidity']}%</div>
                    <div class="weather-cond" style="color:#2d6a4f;">{day['condition']}</div>
                </div>""", unsafe_allow_html=True)

        # Temperature trend chart
        st.markdown("<br>", unsafe_allow_html=True)
        df = pd.DataFrame(weather)
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df["date"], y=df["temp"],
            mode="lines+markers", name="Temperature (°C)",
            line=dict(color="#2d6a4f", width=3),
            marker=dict(size=8, color=["#1b4332"]*5 + ["#52b788"]*5)
        ))
        fig.add_trace(go.Bar(
            x=df["date"], y=df["humidity"],
            name="Humidity (%)", opacity=0.4,
            marker_color="#52b788", yaxis="y2"
        ))
        fig.update_layout(
            title="Weather Trend",
            yaxis=dict(title="Temperature (°C)"),
            yaxis2=dict(title="Humidity (%)", overlaying="y", side="right"),
            legend=dict(orientation="h"),
            plot_bgcolor="white", paper_bgcolor="white",
            height=350, margin=dict(t=40,b=20,l=20,r=20),
            shapes=[dict(type="line", x0=4.5, x1=4.5, y0=0, y1=1,
                         xref="x", yref="paper",
                         line=dict(color="orange", width=2, dash="dash"))],
        )
        fig.add_annotation(x=4.5, y=1, xref="x", yref="paper",
                           text="Today", showarrow=False,
                           font=dict(color="orange"), yanchor="bottom")
        st.plotly_chart(fig, use_container_width=True)

    # ── TAB 3: Disease Prediction ──────────────────────────────────────────────
    with tabs[2]:
        weather = generate_mock_weather(village)
        today = weather[4]
        risk, proba = predict_disease_risk(today['temp'], today['humidity'])

        st.markdown(f"""
        <div class="info-card">
            <b>{'Current Conditions' if lang=='en' else 'ప్రస్తుత పరిస్థితులు'}:</b>
            🌡️ {today['temp']}°C &nbsp; 💧 {today['humidity']}% Humidity &nbsp; {today['condition']}
        </div>""", unsafe_allow_html=True)

        st.markdown(f"<div class='section-title'>🦠 {get_text('disease_prediction')}</div>", unsafe_allow_html=True)

        # Risk gauge
        risk_pct = {"High": 80, "Medium": 50, "Low": 20}[risk]
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=risk_pct,
            domain={"x": [0,1], "y": [0,1]},
            title={"text": f"Disease Risk Level: {risk}"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#2d6a4f"},
                "steps": [
                    {"range": [0, 33], "color": "#c8f7c5"},
                    {"range": [33, 66], "color": "#ffeaa7"},
                    {"range": [66, 100], "color": "#ff7675"},
                ],
            }
        ))
        fig_gauge.update_layout(height=280, margin=dict(t=40,b=0,l=20,r=20))
        st.plotly_chart(fig_gauge, use_container_width=True)

        # Show disease cards for this crop
        crop_diseases = DISEASES.get(selected_crop, [])
        if crop_diseases:
            for disease in crop_diseases:
                d_name = disease["te_name"] if lang=="te" else disease["name"]
                d_desc = disease["te_description"] if lang=="te" else disease["description"]
                d_causes = disease["te_causes"] if lang=="te" else disease["causes"]
                d_risk = disease["risk"]

                st.markdown(f"""
                <div class="disease-card">
                    <div style="display:flex;justify-content:space-between;align-items:center;">
                        <h4 style="margin:0;color:#1b4332;">🦠 {d_name}</h4>
                        {risk_badge(d_risk)}
                    </div>
                    <p style="margin:8px 0 4px;color:#444;">{d_desc}</p>
                    <p style="margin:4px 0;color:#666;font-size:0.9rem;">
                        <b>{'Causes' if lang=='en' else 'కారణాలు'}:</b> {d_causes}
                    </p>
                </div>""", unsafe_allow_html=True)

                audio_text = f"Disease: {disease['name']}. {disease['description']}. Causes: {disease['causes']}."
                play_audio_button(audio_text, key=f"audio_disease_{disease['name']}")
        else:
            st.info(f"{'No specific disease data for this crop. General risk level: ' if lang=='en' else 'ఈ పంటకు నిర్దిష్ట వ్యాధి డేటా లేదు. సాధారణ ప్రమాద స్థాయి: '}{risk}")

        # Preventive measures
        st.markdown(f"<div class='section-title'>🛡️ {get_text('preventive_measures')}</div>", unsafe_allow_html=True)
        measures_en = [
            "Monitor crops daily for early signs of disease",
            "Maintain proper field drainage to reduce humidity",
            "Avoid overhead irrigation; use drip irrigation",
            "Remove and destroy infected plant material",
            "Apply recommended fungicides as preventive spray"
        ]
        measures_te = [
            "వ్యాధి తొలి సంకేతాల కోసం పంటలను రోజూ పర్యవేక్షించండి",
            "తేమ తగ్గించడానికి సరైన పొలం నీడ నిర్వహించండి",
            "ఓవర్‌హెడ్ నీటిపారుదల మానుకోండి; డ్రిప్ ఇరిగేషన్ వాడండి",
            "సోకిన మొక్కల పదార్థాన్ని తొలగించి నాశనం చేయండి",
            "నివారణ స్ప్రేగా సిఫారసు చేయబడిన శిలీంధ్ర నాశనులు వేయండి"
        ]
        measures = measures_te if lang=="te" else measures_en
        for m in measures:
            st.markdown(f"<div style='padding:6px 0;color:#444;'>✅ {m}</div>", unsafe_allow_html=True)

    # ── TAB 4: Image Detection ─────────────────────────────────────────────────
    with tabs[3]:
        st.markdown(f"<div class='section-title'>📷 {get_text('upload_image')}</div>", unsafe_allow_html=True)

        uploaded = st.file_uploader(
            "Upload crop leaf image (JPG/PNG)" if lang=="en" else "పంట ఆకు చిత్రాన్ని అప్‌లోడ్ చేయండి",
            type=["jpg", "jpeg", "png"],
            key="leaf_upload"
        )

        if uploaded:
            img = Image.open(uploaded)
            col_img, col_result = st.columns([1, 1])
            with col_img:
                st.image(img, caption="Uploaded leaf image", use_column_width=True)

            with col_result:
                with st.spinner("🔬 Analyzing image..." if lang=="en" else "🔬 చిత్రం విశ్లేషిస్తున్నాం..."):
                    time.sleep(1.5)
                    result = analyze_crop_image(img, selected_crop)

                disease_name = result["disease"]
                confidence = result["confidence"]
                severity = result["severity"]

                if disease_name == "Healthy":
                    st.markdown(f"""
                    <div style="background:#e8f5e9;border-radius:14px;padding:20px;text-align:center;">
                        <div style="font-size:3rem;">✅</div>
                        <h3 style="color:#2d6a4f;">{'Healthy Crop!' if lang=='en' else 'ఆరోగ్యకరమైన పంట!'}</h3>
                        <p style="color:#555;">{'No disease detected. Confidence: ' if lang=='en' else 'వ్యాధి గుర్తించబడలేదు. నమ్మకం: '}{confidence:.1f}%</p>
                    </div>""", unsafe_allow_html=True)
                else:
                    crop_diseases = DISEASES.get(selected_crop, [])
                    matched = next((d for d in crop_diseases if d["name"]==disease_name), None)
                    d_name_disp = matched["te_name"] if (matched and lang=="te") else disease_name

                    st.markdown(f"""
                    <div class="disease-card">
                        <h4 style="color:#FF4B4B;margin:0;">🦠 {d_name_disp}</h4>
                        <p style="margin:6px 0;"><b>{get_text('severity')}:</b> {severity}</p>
                        <p style="margin:0;"><b>{'Confidence' if lang=='en' else 'నమ్మకం'}:</b> {confidence:.1f}%</p>
                    </div>""", unsafe_allow_html=True)

                    if matched:
                        d_desc = matched["te_description"] if lang=="te" else matched["description"]
                        d_causes = matched["te_causes"] if lang=="te" else matched["causes"]
                        d_cure = matched["te_cure"] if lang=="te" else matched["cure"]
                        st.markdown(f"**{'Description' if lang=='en' else 'వివరణ'}:** {d_desc}")
                        st.markdown(f"**{get_text('causes')}:** {d_causes}")
                        st.markdown(f"**{get_text('cure_steps')}:** {d_cure}")

                        audio_text = f"Disease detected: {disease_name}. {matched['description']}. Treatment: {matched['cure']}"
                        play_audio_button(audio_text, key="img_audio")

            # Confidence chart
            st.markdown("<br>", unsafe_allow_html=True)
            scores_df = pd.DataFrame(list(result["all_scores"].items()), columns=["Disease", "Confidence (%)"])
            fig_bar = px.bar(scores_df, x="Disease", y="Confidence (%)",
                             color="Confidence (%)", color_continuous_scale="Greens",
                             title="Detection Confidence Scores")
            fig_bar.update_layout(height=300, margin=dict(t=40,b=20,l=0,r=0))
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.markdown(f"""
            <div style="background:#f8f9fa;border:2px dashed #c8e6c9;border-radius:16px;
                 padding:40px;text-align:center;color:#888;">
                <div style="font-size:3rem;">📸</div>
                <p>{'Take or upload a photo of the crop leaf to detect diseases' if lang=='en' else 'వ్యాధులు గుర్తించడానికి పంట ఆకు ఫోటో తీయండి లేదా అప్‌లోడ్ చేయండి'}</p>
            </div>""", unsafe_allow_html=True)

    # ── TAB 5: Pesticide Recommendation ───────────────────────────────────────
    with tabs[4]:
        st.markdown(f"<div class='section-title'>💊 {get_text('pesticide_rec')}</div>", unsafe_allow_html=True)
        crop_diseases = DISEASES.get(selected_crop, [])

        if crop_diseases:
            for disease in crop_diseases:
                d_name = disease["te_name"] if lang=="te" else disease["name"]
                pesticide = disease["pesticide"]
                dosage = disease["te_dosage"] if lang=="te" else disease["dosage"]
                prec = disease["te_precautions"] if lang=="te" else disease["precautions"]
                organic = disease["te_organic"] if lang=="te" else disease["organic"]
                usage = disease["te_cure"] if lang=="te" else disease["cure"]

                st.markdown(f"""
                <div class="pesticide-card">
                    <h4 style="color:#2d6a4f;margin:0 0 10px;">🧪 {get_text('pesticide_rec')}: {d_name}</h4>
                    <table style="width:100%;border-collapse:collapse;">
                        <tr>
                            <td style="padding:6px;color:#666;width:40%;">💊 {'Pesticide' if lang=='en' else 'పురుగుమందు'}</td>
                            <td style="padding:6px;font-weight:600;color:#1b4332;">{pesticide}</td>
                        </tr>
                        <tr style="background:#f8f9fa;">
                            <td style="padding:6px;color:#666;">{get_text('dosage')}</td>
                            <td style="padding:6px;font-weight:600;">{dosage}</td>
                        </tr>
                        <tr>
                            <td style="padding:6px;color:#666;">📋 {'Usage' if lang=='en' else 'వాడకం'}</td>
                            <td style="padding:6px;">{usage}</td>
                        </tr>
                        <tr style="background:#f8f9fa;">
                            <td style="padding:6px;color:#666;">⚠️ {get_text('precautions')}</td>
                            <td style="padding:6px;">{prec}</td>
                        </tr>
                        <tr>
                            <td style="padding:6px;color:#666;">🌿 {get_text('organic_alt')}</td>
                            <td style="padding:6px;color:#2d6a4f;">{organic}</td>
                        </tr>
                    </table>
                </div>""", unsafe_allow_html=True)

                audio_text = (f"For {disease['name']}, use {pesticide}. Dosage: {disease['dosage']}. "
                              f"Precautions: {disease['precautions']}. Organic option: {disease['organic']}")
                play_audio_button(audio_text, key=f"pest_audio_{disease['name']}")
        else:
            st.info("Select a crop with disease data for pesticide recommendations.")

        # General safety tips
        st.markdown(f"<div class='section-title' style='margin-top:20px;'>⚠️ {'Safety Tips' if lang=='en' else 'భద్రతా చిట్కాలు'}</div>", unsafe_allow_html=True)
        tips_en = ["Always wear protective gloves and mask", "Spray early morning or evening",
                   "Keep children away during spraying", "Wash hands thoroughly after handling pesticides",
                   "Store pesticides in original containers, out of reach of children"]
        tips_te = ["ఎల్లప్పుడూ రక్షణ గ్లవ్స్ మరియు మాస్క్ ధరించండి", "తెల్లవారుజామున లేదా సాయంత్రం పిచికారి చేయండి",
                   "పిచికారి సమయంలో పిల్లలను దూరంగా ఉంచండి", "పురుగుమందులు తాకిన తర్వాత చేతులు బాగా కడుక్కోండి",
                   "పురుగుమందులు అసలు పాత్రలలో, పిల్లలకు అందకుండా నిల్వ చేయండి"]
        tips = tips_te if lang=="te" else tips_en
        for tip in tips:
            st.markdown(f"<div style='padding:5px 0;'>⚠️ {tip}</div>", unsafe_allow_html=True)

# ─── MODULE 2: Market Intelligence ───────────────────────────────────────────
def page_module2():
    render_header()
    lang = st.session_state.language
    village = st.session_state.village
    crops = st.session_state.selected_crops

    st.markdown(f"<h2 style='color:#1b4332;'>📊 {get_text('module2')}</h2>", unsafe_allow_html=True)

    tabs = st.tabs([
        f"🌍 {get_text('market_analysis')}",
        f"💰 {get_text('profit_estimation')}",
    ])

    # ── TAB 1: Market Demand ──────────────────────────────────────────────────
    with tabs[0]:
        selected_crop = st.selectbox(
            "Select Crop" if lang=="en" else "పంట ఎంచుకోండి",
            crops if crops else list(MARKET_DATA.keys()),
            key="market_crop"
        )

        market = MARKET_DATA.get(selected_crop, {})
        if not market:
            st.warning("Market data not available for this crop.")
            return

        demand = market["demand"]
        price_var = market["price_variation"]
        base_price = market["base_price"]

        # Sort by demand
        demand_order = {"High": 0, "Medium": 1, "Low": 2}
        sorted_markets = sorted(demand.items(), key=lambda x: demand_order[x[1]])

        st.markdown(f"<div class='section-title'>🏪 {'Market Demand Overview' if lang=='en' else 'మార్కెట్ డిమాండ్ అవలోకనం'}</div>", unsafe_allow_html=True)

        for market_name, demand_level in sorted_markets:
            price = base_price * price_var[demand_level]
            color = get_demand_color(demand_level)
            is_home = "⭐ " if market_name == village else ""

            st.markdown(f"""
            <div class="market-card">
                <div>
                    <b style="color:#1b4332;">{is_home}{market_name}</b>
                    <div style="color:#888;font-size:0.85rem;">{get_text('price_per_quintal')}: ₹{price:,.0f}</div>
                </div>
                <span style="background:{color};color:white;padding:5px 14px;border-radius:12px;font-weight:600;">
                    {demand_level}
                </span>
            </div>""", unsafe_allow_html=True)

        # Demand pie chart
        st.markdown("<br>", unsafe_allow_html=True)
        demand_counts = {"High": 0, "Medium": 0, "Low": 0}
        for d in demand.values():
            demand_counts[d] += 1

        fig_pie = go.Figure(go.Pie(
            labels=list(demand_counts.keys()),
            values=list(demand_counts.values()),
            hole=0.4,
            marker_colors=["#2ecc71", "#FFA500", "#FF4B4B"],
        ))
        fig_pie.update_layout(
            title=f"Demand Distribution – {selected_crop}",
            height=320, margin=dict(t=50,b=0,l=0,r=0)
        )
        st.plotly_chart(fig_pie, use_container_width=True)

        # Best market recommendation
        best_market = sorted_markets[0][0]
        best_demand = sorted_markets[0][1]
        best_price = base_price * price_var[best_demand]

        best_msg_en = f"{selected_crop} has highest demand in {best_market}. Estimated price: ₹{best_price:,.0f} per quintal."
        best_msg_te = f"{selected_crop} కు {best_market}లో అత్యధిక డిమాండ్ ఉంది. అంచనా ధర: ₹{best_price:,.0f} క్వింటాల్‌కు."
        best_msg = best_msg_te if lang=="te" else best_msg_en

        st.markdown(f"""
        <div style="background:linear-gradient(135deg,#2d6a4f,#52b788);color:white;
             border-radius:16px;padding:20px;margin-top:10px;text-align:center;">
            <div style="font-size:1.5rem;">🏆</div>
            <b style="font-size:1.1rem;">{get_text('best_market')}</b>
            <h2 style="margin:5px 0;color:#95d5b2;">{best_market}</h2>
            <p style="margin:0;opacity:0.9;">{best_msg}</p>
        </div>""", unsafe_allow_html=True)

        play_audio_button(best_msg_en, key="market_audio")

    # ── TAB 2: Profit Estimation ───────────────────────────────────────────────
    with tabs[1]:
        st.markdown(f"<div class='section-title'>💰 {get_text('profit_estimation')}</div>", unsafe_allow_html=True)

        st.markdown(f"""
        <div class="info-card">
            <b>{'Enter your cultivation details below' if lang=='en' else 'దిగువ మీ సాగు వివరాలు నమోదు చేయండి'}</b>
        </div>""", unsafe_allow_html=True)

        # Add multiple crops for profit calculation
        crop_inputs = {}
        available_crops = crops if crops else list(MARKET_DATA.keys())

        for crop_name in available_crops:
            if crop_name in MARKET_DATA:
                crop_data_item = next((c for c in CROPS if c["name"]==crop_name), None)
                emoji = crop_data_item["emoji"] if crop_data_item else "🌿"
                display = crop_data_item["te"] if (crop_data_item and lang=="te") else crop_name
                acres = st.number_input(
                    f"{emoji} {display} – {get_text('acres')}",
                    min_value=0.0, max_value=100.0, value=0.0, step=0.5,
                    key=f"acres_{crop_name}"
                )
                if acres > 0:
                    crop_inputs[crop_name] = acres

        if st.button(f"🧮 {get_text('calculate_profit')}", key="calc_profit"):
            if not crop_inputs:
                st.warning("Please enter acreage for at least one crop." if lang=="en"
                           else "కనీసం ఒక పంటకు ఎకరాలు నమోదు చేయండి.")
            else:
                st.markdown("<br>", unsafe_allow_html=True)
                total_profit = 0
                results = []

                for crop_name, acres in crop_inputs.items():
                    market = MARKET_DATA.get(crop_name, {})
                    demand = market.get("demand", {})
                    price_var = market.get("price_variation", {})
                    base_price = market.get("base_price", 2000)
                    yield_per_acre = market.get("yield_per_acre", 10)

                    sorted_mkts = sorted(demand.items(),
                                        key=lambda x: {"High":0,"Medium":1,"Low":2}[x[1]])
                    best_mkt, best_demand_lvl = sorted_mkts[0]
                    final_price = predict_market_price(crop_name, best_mkt, acres,
                                                      base_price, best_demand_lvl)
                    total_yield = acres * yield_per_acre
                    profit = total_yield * final_price
                    total_profit += profit
                    results.append({
                        "crop": crop_name,
                        "acres": acres,
                        "best_market": best_mkt,
                        "demand": best_demand_lvl,
                        "price": final_price,
                        "yield": total_yield,
                        "profit": profit
                    })

                # Show results
                for r in results:
                    crop_item = next((c for c in CROPS if c["name"]==r["crop"]), None)
                    emoji = crop_item["emoji"] if crop_item else "🌿"
                    disp = crop_item["te"] if (crop_item and lang=="te") else r["crop"]
                    color = get_demand_color(r["demand"])

                    st.markdown(f"""
                    <div class="info-card">
                        <h4 style="margin:0;color:#1b4332;">{emoji} {disp}</h4>
                        <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:10px;">
                            <div><b>📍 {'Best Market' if lang=='en' else 'ఉత్తమ మార్కెట్'}:</b> {r['best_market']}</div>
                            <div><b>📊 {'Demand' if lang=='en' else 'డిమాండ్'}:</b> 
                                <span style="color:{color};font-weight:700;">{r['demand']}</span></div>
                            <div><b>⚖️ {'Yield' if lang=='en' else 'దిగుబడి'}:</b> {r['yield']:.0f} quintals</div>
                            <div><b>💵 {'Price' if lang=='en' else 'ధర'}:</b> ₹{r['price']:,.0f}/quintal</div>
                        </div>
                        <div style="margin-top:10px;font-size:1.1rem;color:#2d6a4f;font-weight:700;">
                            {'Expected Revenue' if lang=='en' else 'అంచనా ఆదాయం'}: ₹{r['profit']:,.0f}
                        </div>
                    </div>""", unsafe_allow_html=True)

                # Total profit card
                profit_msg_en = f"Total estimated profit from {len(results)} crop(s): Rupees {total_profit:,.0f}"
                profit_msg_te = f"{len(results)} పంట(ల) నుండి మొత్తం అంచనా లాభం: రూపాయలు {total_profit:,.0f}"

                st.markdown(f"""
                <div class="profit-result">
                    <div style="font-size:1rem;opacity:0.9;">{get_text('expected_profit')}</div>
                    <div class="profit-amount">₹{total_profit:,.0f}</div>
                    <div style="font-size:0.9rem;opacity:0.8;margin-top:5px;">
                        {'From ' + str(len(results)) + ' crop(s) across ' + str(sum(r['acres'] for r in results)) + ' acres' if lang=='en'
                         else str(len(results)) + ' పంట(ల) నుండి ' + str(sum(r['acres'] for r in results)) + ' ఎకరాల్లో'}
                    </div>
                </div>""", unsafe_allow_html=True)

                play_audio_button(profit_msg_en, key="profit_audio")

                # Bar chart comparison
                if len(results) > 1:
                    fig_profit = px.bar(
                        pd.DataFrame(results),
                        x="crop", y="profit",
                        color="demand",
                        color_discrete_map={"High": "#2ecc71", "Medium": "#FFA500", "Low": "#FF4B4B"},
                        title="Profit Comparison by Crop",
                        labels={"profit": "Expected Revenue (₹)", "crop": "Crop"}
                    )
                    fig_profit.update_layout(height=350, margin=dict(t=50,b=20,l=0,r=0))
                    st.plotly_chart(fig_profit, use_container_width=True)

# ─── Router ───────────────────────────────────────────────────────────────────
def main():
    page = st.session_state.page

    if not st.session_state.logged_in:
        page_login()
    elif page == "setup_village":
        page_setup_village()
    elif page == "setup_crops":
        page_setup_crops()
    elif page == "module1":
        page_module1()
    elif page == "module2":
        page_module2()
    else:
        page_home()

if __name__ == "__main__":
    main()
