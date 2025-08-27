# utils/preprocess.py

import pandas as pd
import joblib
import numpy as np

# Load saved columns and scaler
SCALER = joblib.load("model/scaler.pkl")
COLUMNS = joblib.load("model/columns.pkl")

def preprocess_uploaded_csv(file_path):
    # Load uploaded log file
    df = pd.read_csv(file_path)

    # Ensure only known columns are used
    df_encoded = pd.get_dummies(df)
    for col in COLUMNS:
        if col not in df_encoded:
            df_encoded[col] = 0
    df_encoded = df_encoded[COLUMNS]  # keep column order consistent

    # Scale using saved scaler
    scaled_data = SCALER.transform(df_encoded)
    return scaled_data, df_encoded
