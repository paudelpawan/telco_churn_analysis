

import os
import pandas as pd
from sqlalchemy import create_engine, text

# ========= CONFIG =========
# Example: mysql+pymysql://USER:PASSWORD@HOST:PORT/DB
MYSQL_USER = "root"
MYSQL_PASS = os.getenv("MYSQL_PASS")
MYSQL_HOST = "127.0.0.1"
MYSQL_PORT = 3306
DB_NAME    = "telco"

EXCEL_PATH = "Telco.xlsx"  # update path if needed
SHEET_NAME = "Telco"

# ========= CONNECT =========
engine = create_engine(f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASS}@{MYSQL_HOST}:{MYSQL_PORT}/mysql", future=True)

# Create database if not exists
with engine.connect() as conn:
    conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} DEFAULT CHARACTER SET utf8mb4;"))
    conn.commit()

# Reconnect to the new DB
engine = create_engine(f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASS}@{MYSQL_HOST}:{MYSQL_PORT}/{DB_NAME}", future=True)

# ========= CREATE TABLE (DDL) =========
create_table_sql = """
DROP TABLE IF EXISTS telco_churn;
CREATE TABLE telco_churn (
  customerID        VARCHAR(20)  NOT NULL,
  gender            ENUM('Male','Female') NOT NULL,
  SeniorCitizen     TINYINT(1)   NOT NULL,
  Partner           ENUM('Yes','No') NOT NULL,
  Dependents        ENUM('Yes','No') NOT NULL,
  tenure            INT          NOT NULL,
  PhoneService      ENUM('Yes','No') NOT NULL,
  MultipleLines     ENUM('No','Yes','No phone service') NOT NULL,
  InternetService   ENUM('DSL','Fiber optic','No') NOT NULL,
  OnlineSecurity    ENUM('No','Yes','No internet service') NOT NULL,
  OnlineBackup      ENUM('No','Yes','No internet service') NOT NULL,
  DeviceProtection  ENUM('No','Yes','No internet service') NOT NULL,
  TechSupport       ENUM('No','Yes','No internet service') NOT NULL,
  StreamingTV       ENUM('No','Yes','No internet service') NOT NULL,
  StreamingMovies   ENUM('No','Yes','No internet service') NOT NULL,
  Contract          ENUM('Month-to-month','One year','Two year') NOT NULL,
  PaperlessBilling  ENUM('Yes','No') NOT NULL,
  PaymentMethod     ENUM(
                      'Electronic check',
                      'Mailed check',
                      'Bank transfer (automatic)',
                      'Credit card (automatic)'
                    ) NOT NULL,
  MonthlyCharges    DECIMAL(7,2) NOT NULL,
  TotalCharges      DECIMAL(10,2) NULL,
  Churn             ENUM('Yes','No') NOT NULL,
  PRIMARY KEY (customerID),
  KEY idx_churn (Churn),
  KEY idx_contract (Contract),
  KEY idx_tenure (tenure)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
"""

with engine.connect() as conn:
    for stmt in create_table_sql.strip().split(";"):
        s = stmt.strip()
        if s:
            conn.execute(text(s))
    conn.commit()

# ========= READ & CLEAN EXCEL =========
# Your file uses a sheet that stores all CSV in one column; handle both cases robustly.
xls = pd.ExcelFile(EXCEL_PATH)
if SHEET_NAME in xls.sheet_names:
    raw = pd.read_excel(EXCEL_PATH, sheet_name=SHEET_NAME, header=None)
    # If it's a single CSV-like column:
    if raw.shape[1] == 1:
        header = raw.iloc[0, 0].split(",")
        data = raw.iloc[1:, 0].str.split(",", expand=True)
        data.columns = header
        df = data
    else:
        # Normal case
        df = pd.read_excel(EXCEL_PATH, sheet_name=SHEET_NAME)
else:
    # Fallback: first sheet
    df = pd.read_excel(EXCEL_PATH, header=0)

# Trim whitespace from column names and string cells
df.columns = [c.strip() for c in df.columns]
for col in df.columns:
    if df[col].dtype == "object":
        df[col] = df[col].astype(str).str.strip()

# Ensure expected columns exist
expected = [
    'customerID','gender','SeniorCitizen','Partner','Dependents','tenure',
    'PhoneService','MultipleLines','InternetService','OnlineSecurity',
    'OnlineBackup','DeviceProtection','TechSupport','StreamingTV',
    'StreamingMovies','Contract','PaperlessBilling','PaymentMethod',
    'MonthlyCharges','TotalCharges','Churn'
]
missing = [c for c in expected if c not in df.columns]
if missing:
    raise ValueError(f"Missing expected columns: {missing}")

# Type fixes
df['SeniorCitizen'] = pd.to_numeric(df['SeniorCitizen'], errors='coerce').fillna(0).astype(int)
df['tenure'] = pd.to_numeric(df['tenure'], errors='coerce').fillna(0).astype(int)
df['MonthlyCharges'] = pd.to_numeric(df['MonthlyCharges'], errors='coerce')
# Blank TotalCharges → NaN → stays NULL in SQL
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'].replace('', pd.NA), errors='coerce')

# Optional: dedupe by customerID (keep last)
df = df.drop_duplicates(subset=['customerID'], keep='last')

# ========= INSERT =========
# Use to_sql to a temp table, then insert into ENUM table for strict typing
with engine.begin() as conn:
    tmp_table = "telco_churn_tmp"
    df.to_sql(tmp_table, con=conn, if_exists='replace', index=False)

    # Insert with casts to enforce DECIMAL & ENUM constraints
    insert_sql = """
    INSERT INTO telco_churn (
      customerID, gender, SeniorCitizen, Partner, Dependents, tenure,
      PhoneService, MultipleLines, InternetService, OnlineSecurity,
      OnlineBackup, DeviceProtection, TechSupport, StreamingTV,
      StreamingMovies, Contract, PaperlessBilling, PaymentMethod,
      MonthlyCharges, TotalCharges, Churn
    )
    SELECT
      customerID,
      gender,
      CAST(SeniorCitizen AS UNSIGNED),
      Partner,
      Dependents,
      CAST(tenure AS UNSIGNED),
      PhoneService,
      MultipleLines,
      InternetService,
      OnlineSecurity,
      OnlineBackup,
      DeviceProtection,
      TechSupport,
      StreamingTV,
      StreamingMovies,
      Contract,
      PaperlessBilling,
      PaymentMethod,
      CAST(MonthlyCharges AS DECIMAL(7,2)),
      CAST(TotalCharges AS DECIMAL(10,2)),
      Churn
    FROM telco_churn_tmp;
    """
    conn.execute(text("DELETE FROM telco_churn;"))
    conn.execute(text(insert_sql))
    conn.execute(text(f"DROP TABLE {tmp_table};"))

print("Loaded telco_churn successfully!")
