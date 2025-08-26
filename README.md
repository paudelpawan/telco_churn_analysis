# Telco Customer Churn Analytics

## 📌 What
This project analyzes customer churn for a telecom company using the [Telco Customer Churn dataset](https://www.kaggle.com/datasets/blastchar/telco-customer-churn).  
The goal is to **predict churn**, identify **high-risk customer segments**, and **quantify revenue at risk**.  
Results are delivered through **machine learning models, MySQL queries, and Tableau dashboards** for business stakeholders.

---

## 🛠️ Tech Stack
- **Data Storage/Queries:** MySQL  
- **Python:** pandas, numpy, seaborn, matplotlib, scikit-learn, XGBoost, SQLAlchemy, PyMySQL, openpyxl, joblib  
- **Visualization:** Tableau 
- **Environment:** Jupyter Notebook (analysis) + PyCharm/VS Code (scripts)

---

## 🚀 How to Run

### 1. Setup
Clone the repository and install dependencies:
```bash
git clone https://github.com/paudelpawan/telco-churn-analytics.git
cd telco-churn-analytics
pip install -r requirements.txt
```

### 2. Load data into MySQL
You can load the dataset into MySQL in **two ways**:

**Option A: Using Python script**
```bash
python src/load_sql.py
```
Creates the telco_churn table and loads the dataset into MySQL.

**Option B: Using MySQL Table Import Wizard**
- **Open MySQL Workbench (or another client).**
- **Create a database called telco.**
- **Use Table Data Import Wizard to import Telco.xlsx into a new table named telco_churn.**
- **Make sure the column types (numeric vs categorical) are set correctly.**
### 3. Exploratory Data Analysis (EDA) & Modeling
All analysis and modeling are combined in a single Jupyter Notebook.
Notebook: churn_analysis.html
Contents:
- **EDA**
- **Distribution of churn**
- **Tenure, MonthlyCharges, TotalCharges analysis**
- **Churn by contract, internet service, payment method**
- **Feature Engineering**
- **Model Training & Evaluation**
- **Logistic Regression (baseline)**
- **Random Forest (with feature importances)**
- **XGBoost (best ROC AUC ~0.83)**
### 4. Write Predictions to MySQL
```bash
python src/score.py
```
Writes churn probabilities and predicted labels into telco_churn_scores.
### 5. Tableau Dashboards
- **Connect Tableau to MySQL**
- **Use SQL views (vw_telco_customer_scores, vw_kpi_by_decile, etc.)**
- **Dashboards include:**
KPI summary (churn %, revenue at risk),
Lift by decile chart,
Contract × Risk heatmap,
High-risk customer list

### 📑 Data ###
- **Dataset:** Kaggle — Telco Customer Churn
- **Rows:** 7,043
- **Columns:** 21 (demographics, services, billing, churn flag)
- **Preprocessing:**
Converted Churn → binary target (Yes=1, No=0),
Cleaned TotalCharges (empty → NaN → imputed),
Engineered tenure_bucket feature for churn segmentation
