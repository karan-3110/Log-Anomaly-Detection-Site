
# Anomaly Detection in Log Files

## 📌 Project Overview
This project focuses on detecting anomalies in network log files using machine learning techniques.  
The main objective is to distinguish between normal traffic and various types of network attacks.

The system uses an **Isolation Forest** for anomaly detection and a **Random Forest Classifier** to classify the type of detected attacks.

---

## 📂 Dataset
- **Name:** KDD Cup 1999 Dataset (20% subset used)
- **Source:** [KDD Cup 1999 Data](http://kdd.ics.uci.edu/databases/kddcup99/kddcup99.html)
- **Records:** 25,192
- **Features:** 41 features + 1 label column + difficulty score
- **Labels:** `normal` or one of multiple attack types (e.g., neptune, smurf, portsweep)

---

## 🛠 Technologies Used
- **Programming Language:** Python
- **Libraries:**
  - pandas, numpy
  - scikit-learn
  - seaborn, matplotlib
- **IDE:** Jupyter Notebook / VS Code
- **Framework:** Flask (for deployment)

---

## 🚀 Project Workflow
1. **Data Loading & Preprocessing**
   - Added column names to dataset
   - Encoded categorical variables
   - Created binary labels: `0` for normal, `1` for attacks

2. **Exploratory Data Analysis (EDA)**
   - Checked class distribution
   - Generated correlation heatmaps for features
   - Visualized attack distribution

3. **Model 1: Isolation Forest (Anomaly Detection)**
   - Trained on **only normal** records
   - Used for binary classification: anomaly or normal
   - Tuned parameters for better recall

4. **Model 2: Random Forest (Attack Classification)**
   - Trained on anomalies detected by Model 1
   - Classified into specific attack types

5. **Final Prediction**
   - Combined results to get `Normal` vs `Attack Type`

6. **Evaluation**
   - Confusion Matrix & Classification Report for both stages
   - Accuracy: **98.72%** in final stage

---

## 📊 Key Results
- **Anomaly Detection Accuracy:** 94.29%
- **Final Classification Accuracy:** 98.72%
- Low false positives and false negatives
- Correct identification of major attack types like `neptune`, `smurf`, `portsweep`

---

## 🌐 Deployment
The project is deployed as a **Flask Web App** with:
- File upload functionality for log files
- Backend processing for anomaly detection
- Display of results in tabular format

---

## 📅 Internship Details
- **Intern Name:** Kulwinder Singh
- **Intern ID:** A25305233168
- **University:** Amity University, Mohali, Punjab
- **Organization:** CDAC Mohali
- **Supervisor:** Dr. Neeraj Sharma
- **Project Duration:** 23 June 2025 – 6 August 2025
- **Project Title:** Anomaly Detection in Log Files

---

## 📜 How to Run the Project
1. Clone this repository:
   ```bash
   git clone <repo_url>
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run Flask app:
   ```bash
   python app.py
   ```
4. Open browser at `http://127.0.0.1:5000`

---

## 📧 Contact
For queries, contact **Kulwinder Singh** at `kulwinder@example.com`
