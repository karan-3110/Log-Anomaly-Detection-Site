# utils/predict.py

import joblib

# Load model
MODEL = joblib.load("model/iso_model.pkl")

def predict_anomalies(scaled_data):
    predictions = MODEL.predict(scaled_data)
    return predictions  # -1 = normal, 1 = anomaly
