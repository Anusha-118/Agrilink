import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor
from sklearn.preprocessing import LabelEncoder
import joblib
import os

# ─── Weather-based Disease Prediction Model ───────────────────────────────────

def train_disease_model():
    """Train a simple ML model for weather-based disease prediction."""
    np.random.seed(42)
    n = 500
    temps = np.random.uniform(15, 42, n)
    humidities = np.random.uniform(40, 100, n)
    rainfall = np.random.uniform(0, 50, n)

    labels = []
    for t, h, r in zip(temps, humidities, rainfall):
        if h > 80 and t > 25 and t < 35:
            labels.append(2)  # High risk
        elif h > 65 and t > 20:
            labels.append(1)  # Medium risk
        else:
            labels.append(0)  # Low risk

    X = np.column_stack([temps, humidities, rainfall])
    y = np.array(labels)

    model = RandomForestClassifier(n_estimators=50, random_state=42)
    model.fit(X, y)
    return model

def predict_disease_risk(temp, humidity, rainfall=10):
    """Predict disease risk level: 0=Low, 1=Medium, 2=High"""
    model = train_disease_model()
    X = np.array([[temp, humidity, rainfall]])
    pred = model.predict(X)[0]
    proba = model.predict_proba(X)[0]
    risk_map = {0: "Low", 1: "Medium", 2: "High"}
    return risk_map[pred], proba

# ─── Market Price Prediction Model ────────────────────────────────────────────

def predict_market_price(crop, location, acres, base_price, demand_level):
    """Predict market price and profit using a simple regression model."""
    demand_map = {"High": 1.2, "Medium": 1.0, "Low": 0.8}
    seasonal_factor = np.random.uniform(0.95, 1.10)
    price = base_price * demand_map.get(demand_level, 1.0) * seasonal_factor
    return round(price, 0)

# ─── Image Disease Detection (Mock CNN) ────────────────────────────────────────

DISEASE_CLASSES = {
    "Rice": ["Blast Disease", "Brown Spot", "Leaf Blight", "Healthy"],
    "Chillies": ["Anthracnose", "Leaf Curl", "Powdery Mildew", "Healthy"],
    "Cotton": ["Bollworm", "Leaf Spot", "Wilt", "Healthy"],
    "Tomato": ["Early Blight", "Late Blight", "Mosaic Virus", "Healthy"],
    "Wheat": ["Rust", "Powdery Mildew", "Smut", "Healthy"],
    "Groundnut": ["Leaf Spot", "Rust", "Stem Rot", "Healthy"],
    "Maize": ["Blight", "Gray Leaf Spot", "Ear Rot", "Healthy"],
    "Black Gram": ["Yellow Mosaic", "Leaf Crinkle", "Powdery Mildew", "Healthy"],
    "Sugarcane": ["Red Rot", "Smut", "Grassy Shoot", "Healthy"],
    "Turmeric": ["Leaf Blotch", "Rhizome Rot", "Leaf Spot", "Healthy"],
    "Onion": ["Purple Blotch", "Downy Mildew", "Basal Rot", "Healthy"],
    "Banana": ["Panama Wilt", "Sigatoka", "Bunchy Top", "Healthy"],
}

SEVERITY_LEVELS = ["Mild (20-30%)", "Moderate (40-60%)", "Severe (70-90%)"]

def analyze_crop_image(image, crop_name):
    """
    Mock image analysis. In production, replace with real CNN model.
    Returns disease prediction with confidence scores.
    """
    import random
    classes = DISEASE_CLASSES.get(crop_name, ["Unknown Disease", "Healthy"])
    
    # Simulate ML prediction
    scores = np.random.dirichlet(np.ones(len(classes)) * 2)
    predicted_idx = np.argmax(scores)
    predicted_class = classes[predicted_idx]
    confidence = scores[predicted_idx] * 100
    severity = random.choice(SEVERITY_LEVELS) if predicted_class != "Healthy" else "None"
    
    return {
        "disease": predicted_class,
        "confidence": confidence,
        "severity": severity,
        "all_scores": dict(zip(classes, scores * 100))
    }

# ─── Weather Simulation (when API unavailable) ────────────────────────────────

def generate_mock_weather(location, days=10):
    """Generate realistic mock weather data for Andhra Pradesh."""
    np.random.seed(hash(location) % 100)
    base_temp = {"Guntur": 32, "Kurnool": 34, "Gudlavalleru": 31,
                 "Ongole": 30, "Proddatur": 33}.get(location, 31)
    
    dates = pd.date_range(end=pd.Timestamp.today(), periods=5).tolist() + \
            pd.date_range(start=pd.Timestamp.today() + pd.Timedelta(days=1), periods=5).tolist()
    
    weather_data = []
    for i, date in enumerate(dates):
        temp = base_temp + np.random.uniform(-3, 4)
        humidity = np.random.uniform(55, 90)
        rainfall = np.random.uniform(0, 20) if np.random.random() > 0.6 else 0
        condition = "Rainy" if rainfall > 5 else ("Cloudy" if humidity > 75 else "Sunny")
        weather_data.append({
            "date": date.strftime("%d %b"),
            "temp": round(temp, 1),
            "humidity": round(humidity, 1),
            "rainfall": round(rainfall, 1),
            "condition": condition,
            "is_forecast": i >= 5
        })
    return weather_data
