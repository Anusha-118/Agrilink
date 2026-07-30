import streamlit as st
from gtts import gTTS
import tempfile
import os
import base64
from data.constants import TRANSLATIONS

def get_text(key, lang=None):
    """Get translated text for given key."""
    if lang is None:
        lang = st.session_state.get("language", "en")
    return TRANSLATIONS.get(lang, TRANSLATIONS["en"]).get(key, key)

def text_to_speech(text, lang_code="en"):
    """Convert text to speech and return audio bytes."""
    try:
        tts_lang = "te" if lang_code == "te" else "en"
        tts = gTTS(text=text, lang=tts_lang, slow=False)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
            tts.save(f.name)
            with open(f.name, "rb") as audio_file:
                audio_bytes = audio_file.read()
        os.unlink(f.name)
        return audio_bytes
    except Exception as e:
        return None

def play_audio_button(text, label="🔊 Play Audio", key=None):
    """Render an audio playback button."""
    lang = st.session_state.get("language", "en")
    if st.button(label, key=key):
        audio_bytes = text_to_speech(text, lang)
        if audio_bytes:
            st.audio(audio_bytes, format="audio/mp3")
        else:
            st.warning("Audio not available. Please check internet connection.")

def get_risk_color(risk):
    colors = {"High": "#FF4B4B", "Medium": "#FFA500", "Low": "#2ecc71"}
    return colors.get(risk, "#888888")

def get_demand_color(demand):
    colors = {"High": "#2ecc71", "Medium": "#FFA500", "Low": "#FF4B4B"}
    return colors.get(demand, "#888888")

def risk_badge(risk):
    color = get_risk_color(risk)
    return f'<span style="background:{color};color:white;padding:3px 10px;border-radius:12px;font-weight:bold;font-size:13px;">{risk}</span>'

def demand_badge(demand):
    color = get_demand_color(demand)
    return f'<span style="background:{color};color:white;padding:3px 10px;border-radius:12px;font-weight:bold;font-size:13px;">{demand}</span>'

def local_css():
    return """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Poppins', sans-serif;
    }
    
    /* Hide default streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display: none;}
    
    /* App background */
    .stApp {
        background: linear-gradient(135deg, #f0f7e6 0%, #e8f5e9 50%, #f1f8e9 100%);
    }
    
    /* Top header bar */
    .agrilink-header {
        background: linear-gradient(135deg, #2d6a4f 0%, #1b4332 100%);
        padding: 15px 20px;
        border-radius: 0 0 20px 20px;
        margin: -1rem -1rem 1.5rem -1rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    .agrilink-logo {
        font-size: 1.8rem;
        font-weight: 700;
        color: #fff;
        letter-spacing: 1px;
    }
    .agrilink-logo span {
        color: #95d5b2;
    }
    
    /* Cards */
    .info-card {
        background: white;
        border-radius: 16px;
        padding: 18px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        margin-bottom: 12px;
        border-left: 4px solid #2d6a4f;
    }
    .metric-card {
        background: linear-gradient(135deg, #2d6a4f, #52b788);
        color: white;
        border-radius: 16px;
        padding: 18px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        margin: 5px 0;
    }
    .metric-label {
        font-size: 0.85rem;
        opacity: 0.9;
    }
    .disease-card {
        background: white;
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        border-left: 5px solid #FF4B4B;
        margin-bottom: 15px;
    }
    .pesticide-card {
        background: white;
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        border-left: 5px solid #2d6a4f;
        margin-bottom: 15px;
    }
    .market-card {
        background: white;
        border-radius: 16px;
        padding: 18px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        margin-bottom: 10px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    
    /* Crop grid */
    .crop-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 12px;
        margin: 15px 0;
    }
    .crop-item {
        background: white;
        border-radius: 16px;
        padding: 15px 10px;
        text-align: center;
        cursor: pointer;
        border: 2px solid #e0e0e0;
        transition: all 0.2s;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }
    .crop-item:hover {
        border-color: #2d6a4f;
        transform: translateY(-2px);
    }
    .crop-item.selected {
        border-color: #2d6a4f;
        background: #e8f5e9;
        box-shadow: 0 4px 12px rgba(45,106,79,0.3);
    }
    .crop-emoji {
        font-size: 2.5rem;
        display: block;
    }
    .crop-name {
        font-weight: 600;
        font-size: 0.85rem;
        margin-top: 5px;
        color: #2d6a4f;
    }
    
    /* Primary button */
    .stButton > button {
        background: linear-gradient(135deg, #2d6a4f, #52b788) !important;
        color: white !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 12px 30px !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        width: 100% !important;
        transition: all 0.2s !important;
        box-shadow: 0 4px 12px rgba(45,106,79,0.3) !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 16px rgba(45,106,79,0.4) !important;
    }
    
    /* Login card */
    .login-card {
        background: white;
        border-radius: 24px;
        padding: 35px 30px;
        box-shadow: 0 8px 30px rgba(0,0,0,0.12);
        max-width: 400px;
        margin: 20px auto;
    }
    
    /* Section headers */
    .section-title {
        font-size: 1.2rem;
        font-weight: 700;
        color: #1b4332;
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        background: white;
        border-radius: 14px;
        padding: 5px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px !important;
        font-weight: 600 !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #2d6a4f, #52b788) !important;
        color: white !important;
    }
    
    /* Progress bar */
    .stProgress > div > div {
        background: linear-gradient(90deg, #2d6a4f, #52b788) !important;
    }
    
    /* Selectbox */
    .stSelectbox > div > div {
        border-radius: 12px !important;
        border-color: #c8e6c9 !important;
    }
    
    /* Number input */
    .stNumberInput > div > div > input {
        border-radius: 12px !important;
        border-color: #c8e6c9 !important;
    }
    
    /* Text input */
    .stTextInput > div > div > input {
        border-radius: 12px !important;
        border-color: #c8e6c9 !important;
    }

    /* Weather badge */
    .weather-badge {
        background: white;
        border-radius: 14px;
        padding: 14px 10px;
        text-align: center;
        box-shadow: 0 3px 10px rgba(0,0,0,0.08);
        margin: 3px;
    }
    .weather-date { font-size: 0.75rem; color: #888; }
    .weather-temp { font-size: 1.1rem; font-weight: 700; color: #2d6a4f; }
    .weather-hum  { font-size: 0.8rem; color: #555; }
    .weather-cond { font-size: 0.8rem; }
    
    /* Profit result box */
    .profit-result {
        background: linear-gradient(135deg, #1b4332, #2d6a4f);
        color: white;
        border-radius: 20px;
        padding: 25px;
        text-align: center;
        box-shadow: 0 6px 20px rgba(27,67,50,0.3);
        margin-top: 15px;
    }
    .profit-amount {
        font-size: 2.5rem;
        font-weight: 700;
        color: #95d5b2;
    }
    
    /* Responsive on mobile */
    @media (max-width: 600px) {
        .crop-grid { grid-template-columns: repeat(3, 1fr); gap: 8px; }
        .crop-emoji { font-size: 2rem; }
        .metric-value { font-size: 1.5rem; }
    }
    </style>
    """
