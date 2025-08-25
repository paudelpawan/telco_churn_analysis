import pandas as pd
import numpy as np
import os
from sqlalchemy import create_engine, text
import joblib
from datetime import datetime



# ====== CONFIG ======
USER = "root"
PASSWORD = os.getenv("MYSQL_PASS")
HOST = "127.0.0.1"
PORT = 3306
DB   = "telco"

MODEL_PATH = "/Users/pawanpaudel/Desktop/DProject/Data Analytics/xgb_telco_pipeline.joblib"   # or rf_telco_pipeline.joblib
MODEL_NAME = "xgb_telco_pipeline"

# ====== CONNECT ======
engine = create_engine(f"mysql+pymysql://{USER}:{PASSWORD}@{HOST}:{PORT}/{DB}", future=True)

# ====== LOAD DATA TO SCORE ======
df = pd.read_sql("SELECT * FROM telco_churn;", engine)

# Keep ID for join later
ids = df['customerID'].copy()

# Load pipeline (contains the preprocessor)
pipe = joblib.load(MODEL_PATH)

# Align features: drop non-feature cols to match training (we encoded 'Churn01' as target and dropped 'Churn' & 'customerID')
feature_cols = [
    'gender','SeniorCitizen','Partner','Dependents','tenure',
    'PhoneService','MultipleLines','InternetService','OnlineSecurity',
    'OnlineBackup','DeviceProtection','TechSupport','StreamingTV',
    'StreamingMovies','Contract','PaperlessBilling','PaymentMethod',
    'MonthlyCharges','TotalCharges','tenure_bucket'
]
# If you didn’t create 'tenure_bucket' in SQL, you likely created it in Python EDA—recompute here if missing:
if 'tenure_bucket' not in df.columns:
    bins = [-1, 12, 24, 48, 72, np.inf]
    labels = ['0-12','13-24','25-48','49-72','73+']
    df['tenure_bucket'] = pd.cut(pd.to_numeric(df['tenure'], errors='coerce').fillna(0).astype(int),
                                 bins=bins, labels=labels)

X_all = df[feature_cols].copy()

# ====== SCORE ======
proba = pipe.predict_proba(X_all)[:, 1]                 # P(churn = Yes)
pred  = (proba >= 0.5).astype(int)                      # default threshold
pred_label = np.where(pred == 1, "Yes", "No")

scored_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
out = pd.DataFrame({
    "customerID": ids,
    "churn_score": proba.round(6),
    "churn_pred": pred_label,
    "model_name": MODEL_NAME,
    "scored_at": scored_at
})

# ====== WRITE TO MYSQL ======
# Strategy: overwrite the table each run (simplest). If you want history, append instead.
with engine.begin() as conn:
    # Overwrite via temp table to avoid partial states
    out.to_sql("telco_churn_scores_tmp", con=conn, if_exists="replace", index=False)
    conn.execute(text("TRUNCATE TABLE telco_churn_scores;"))
    conn.execute(text("""
        INSERT INTO telco_churn_scores (customerID, churn_score, churn_pred, model_name, scored_at)
        SELECT customerID, churn_score, churn_pred, model_name, scored_at
        FROM telco_churn_scores_tmp;
    """))
    conn.execute(text("DROP TABLE telco_churn_scores_tmp;"))

print(f"Scored {len(out)} customers → telco_churn_scores")
