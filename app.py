from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
import os
import pandas as pd
import joblib
from sklearn.preprocessing import StandardScaler
from flask_socketio import SocketIO
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import threading
from collections import Counter

UPLOAD_FOLDER = 'uploads'
LOG_FOLDER = 'logs'

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
socketio = SocketIO(app, cors_allowed_origins="*")

# --- Load models ---
iso_model = joblib.load('model/iso_model.pkl')
classifier = joblib.load('model/classifier.pkl')
scaler = joblib.load('model/scaler.pkl')
iso_columns = joblib.load('model/columns.pkl')
clf_columns = joblib.load('model/classifier_columns.pkl')

# --- Routes ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'GET':
        return redirect(url_for('index'))

    try:
        if 'file' not in request.files:
            return redirect(request.url)

        file = request.files['file']
        if file.filename == '':
            return redirect(request.url)

        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # ---------- Stage 1: Read and one-hot encode ----------
        df = pd.read_csv(filepath)
        df_encoded = pd.get_dummies(df)

        # Add all missing ISO model columns at once
        missing_iso = [col for col in iso_columns if col not in df_encoded.columns]
        if missing_iso:
            df_encoded = pd.concat(
                [df_encoded, pd.DataFrame(0, index=df_encoded.index, columns=missing_iso)],
                axis=1
            )
        df_encoded = df_encoded[iso_columns]  # reorder

        # ---------- Stage 2: Anomaly Detection ----------
        scaled = scaler.transform(df_encoded)
        preds = (iso_model.predict(scaled) == -1).astype(int)  # 1 = anomaly
        df['Anomaly'] = preds

        # ---------- Stage 3: Attack Type Classification (only anomalies) ----------
        anomalies_df = df[df['Anomaly'] == 1].copy()
        if not anomalies_df.empty:
            anomalies_encoded = pd.get_dummies(anomalies_df)

            # Add all missing classifier columns at once
            missing_clf = [col for col in clf_columns if col not in anomalies_encoded.columns]
            if missing_clf:
                anomalies_encoded = pd.concat(
                    [anomalies_encoded, pd.DataFrame(0, index=anomalies_encoded.index, columns=missing_clf)],
                    axis=1
                )

            anomalies_encoded = anomalies_encoded[clf_columns]  # reorder

            # Predict attack types
            attack_types = classifier.predict(anomalies_encoded)
            df.loc[anomalies_df.index, 'Attack_Type'] = attack_types

        # Non-anomalies always normal
        if 'Attack_Type' not in df.columns:
            df['Attack_Type'] = "normal"
        df.loc[df['Anomaly'] == 0, 'Attack_Type'] = "normal"

        # ---------- Stage 4: Output only anomalies ----------
        df_anomalies = df[df['Anomaly'] == 1].copy()

        # Remove 'label' column from output
        if 'label' in df_anomalies.columns:
            df_anomalies = df_anomalies.drop(columns=['label'])

        anomalies_count = len(df_anomalies)
        attack_summary = Counter(df_anomalies['Attack_Type'])
        top_attacks = dict(attack_summary.most_common(5))

        return render_template(
            'result.html',
            total=anomalies_count,
            anomalies=anomalies_count,
            top_attacks=top_attacks,
            data=df_anomalies.to_html(classes='table table-striped', index=False)  # no index
        )


    except Exception as e:
        print("❌ ERROR:", e)
        return f"An error occurred: {e}"


# --- Observer (unchanged) ---
class LogHandler(FileSystemEventHandler):
    def on_modified(self, event):
        if event.src_path.endswith('.csv'):
            try:
                df = pd.read_csv(event.src_path)
                df_encoded = pd.get_dummies(df)
                missing_cols_iso = [col for col in iso_columns if col not in df_encoded.columns]
                if missing_cols_iso:
                    missing_df_iso = pd.DataFrame(0, index=df_encoded.index, columns=missing_cols_iso)
                    df_encoded = pd.concat([df_encoded, missing_df_iso], axis=1)

                df_encoded = df_encoded[iso_columns]

                scaled = scaler.transform(df_encoded)
                preds = (iso_model.predict(scaled) == -1).astype(int)
                anomalies = int((preds == 1).sum())
                socketio.emit('log_result', {
                    'filename': os.path.basename(event.src_path),
                    'total': len(preds),
                    'anomalies': anomalies
                })
            except Exception as e:
                print(f"[❌] Error processing log: {e}")

def start_observer():
    event_handler = LogHandler()
    observer = Observer()
    observer.schedule(event_handler, path=LOG_FOLDER, recursive=False)
    observer.start()
    try:
        observer.join()
    except KeyboardInterrupt:
        observer.stop()

threading.Thread(target=start_observer, daemon=True).start()

if __name__ == '__main__':
    socketio.run(app, debug=True)
