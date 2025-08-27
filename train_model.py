# train_model.py
import pandas as pd
import joblib
import os
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

# --------------------
# 1. Load & preprocess
# --------------------
df = pd.read_csv("logs/simplified_kdd_dataset.csv")  # with header

# Convert labels to binary for anomaly detection
df['binary_label'] = df['label'].apply(lambda x: 0 if x == 'normal' else 1)

# Drop the binary label from encoding
features = df.drop(columns=['binary_label'])

# One-hot encode categorical cols (here 'label' is kept for classifier, so drop it for ISO model)
iso_features = pd.get_dummies(features.drop(columns=['label']))

# --------------------
# 2. Train IsolationForest on normal data
# --------------------
X_normal = iso_features[df['binary_label'] == 0]
scaler = StandardScaler()
X_normal_scaled = scaler.fit_transform(X_normal)

iso_model = IsolationForest(
    contamination=0.2,  # adjust based on expected anomaly rate
    max_samples=0.8,
    n_estimators=300,
    max_features=1.0,
    bootstrap=True,
    random_state=42
)
iso_model.fit(X_normal_scaled)

# Predict anomalies for all data
X_all_scaled = scaler.transform(iso_features)
df['anomaly_pred'] = (iso_model.predict(X_all_scaled) == -1).astype(int)

# --------------------
# 3. Train RandomForest for attack type classification
# --------------------
flagged = df[(df['anomaly_pred'] == 1) & (df['label'] != 'normal')].copy()
flagged_features = pd.get_dummies(flagged.drop(columns=['label', 'binary_label', 'anomaly_pred']))
feature_cols = flagged_features.columns

X_clf = flagged_features
y_clf = flagged['label']

clf = RandomForestClassifier(n_estimators=100, random_state=42)
clf.fit(X_clf, y_clf)

# --------------------
# 4. Save models and preprocess info
# --------------------
os.makedirs("model", exist_ok=True)
joblib.dump(iso_model, "model/iso_model.pkl")
joblib.dump(clf, "model/classifier.pkl")
joblib.dump(scaler, "model/scaler.pkl")
joblib.dump(list(iso_features.columns), "model/columns.pkl")
joblib.dump(list(feature_cols), "model/classifier_columns.pkl")

print("✅ Models retrained and saved with reduced dataset columns.")
