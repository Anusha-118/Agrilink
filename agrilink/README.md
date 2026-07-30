# 🌾 AGRILINK – Smart Crop Monitoring & Market Intelligence Platform

## 📦 Setup Instructions

### Step 1: Create a Python virtual environment (recommended)
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate
```

### Step 2: Install dependencies
```bash
pip install streamlit pandas numpy scikit-learn Pillow plotly gTTS joblib matplotlib seaborn
```

> **Note:** TensorFlow is optional (the app uses a mock ML model by default).
> If you want real image classification, install tensorflow separately:
> `pip install tensorflow`

### Step 3: Run the application
```bash
cd agrilink
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

---

## 🔐 Login
- Enter any 10-digit mobile number
- Click "Send OTP" — the demo OTP will be shown on screen
- Enter the OTP to log in

---

## 📱 Features
| Module | Features |
|--------|----------|
| Login | Mobile OTP authentication |
| Setup | Village & crop selection |
| Module 1 | Dashboard, Weather, Disease Prediction, Image Detection, Pesticide Recommendation |
| Module 2 | Market Demand Analysis, Profit Estimation |

---

## 🌐 Language Support
- English and Telugu (తెలుగు)
- Toggle language from the top-right dropdown
- Audio playback via Text-to-Speech (requires internet)

---

## 🌾 Supported Crops
Rice, Wheat, Chillies, Cotton, Black Gram, Groundnut, Maize, Sugarcane, Tomato, Turmeric, Onion, Banana

---

## 📍 Supported Villages / Markets
Gudlavalleru, Ongole, Guntur, Kurnool, Proddatur, Krishna District, Vijayawada, Nellore, Tirupati, Kadapa, and more.

---

## 🧠 ML Models Used
1. **Weather Disease Predictor** – RandomForest classifier on temperature + humidity
2. **Image Disease Detector** – Mock CNN (replace with real TensorFlow model for production)
3. **Market Price Predictor** – Rule-based with seasonal randomization

---

## 📁 Project Structure
```
agrilink/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── README.md
├── data/
│   └── constants.py        # Crops, villages, diseases, market data
├── models/
│   └── ml_models.py        # ML model logic
└── utils/
    └── helpers.py          # CSS, translations, TTS helpers
```
