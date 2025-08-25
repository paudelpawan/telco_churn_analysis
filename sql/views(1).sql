USE telco;

CREATE OR REPLACE VIEW vw_telco_customer_scores AS
SELECT
    c.customerID,
    c.gender,
    c.SeniorCitizen,
    c.Partner,
    c.Dependents,
    c.tenure,
    c.PhoneService,
    c.MultipleLines,
    c.InternetService,
    c.OnlineSecurity,
    c.OnlineBackup,
    c.DeviceProtection,
    c.TechSupport,
    c.StreamingTV,
    c.StreamingMovies,
    c.Contract,
    c.PaperlessBilling,
    c.PaymentMethod,
    c.MonthlyCharges,
    c.TotalCharges,
    c.Churn,
    s.churn_score,
    s.churn_pred,
    s.model_name,
    s.scored_at
FROM telco_churn c
LEFT JOIN telco_churn_scores s
  ON c.customerID = s.customerID;
