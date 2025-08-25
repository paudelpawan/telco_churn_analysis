USE telco;
-- Overall churn rate
SELECT 
    COUNT(*) AS total_customers,
    SUM(Churn='Yes') AS churned_customers,
    ROUND(SUM(Churn='Yes')/COUNT(*)*100,2) AS churn_rate_pct
FROM telco_churn;

SELECT 
    Contract,
    COUNT(*) AS customers,
    SUM(Churn='Yes') AS churned,
    ROUND(SUM(Churn='Yes')/COUNT(*)*100,2) AS churn_rate_pct
FROM telco_churn
GROUP BY Contract
ORDER BY churn_rate_pct DESC;

SELECT 
    InternetService,
    COUNT(*) AS customers,
    SUM(Churn='Yes') AS churned,
    ROUND(SUM(Churn='Yes')/COUNT(*)*100,2) AS churn_rate_pct
FROM telco_churn
GROUP BY InternetService
ORDER BY churn_rate_pct DESC;

SELECT 
    Churn,
    ROUND(SUM(MonthlyCharges),2) AS total_monthly_revenue,
    ROUND(AVG(MonthlyCharges),2) AS avg_monthly_charge
FROM telco_churn
GROUP BY Churn;

SELECT 
    CASE 
      WHEN tenure <= 12 THEN '0-12'
      WHEN tenure <= 24 THEN '13-24'
      WHEN tenure <= 48 THEN '25-48'
      WHEN tenure <= 72 THEN '49-72'
      ELSE '73+' 
    END AS tenure_bucket,
    COUNT(*) AS customers,
    SUM(Churn='Yes') AS churned,
    ROUND(SUM(Churn='Yes')/COUNT(*)*100,2) AS churn_rate_pct
FROM telco_churn
GROUP BY tenure_bucket
ORDER BY tenure_bucket;

SELECT customerID, gender, tenure, Contract, InternetService, PaymentMethod,
       MonthlyCharges, TotalCharges, Churn
FROM telco_churn
WHERE Contract = 'Month-to-month'
  AND InternetService = 'Fiber optic'
  AND OnlineSecurity = 'No'
  AND TechSupport = 'No'
  AND Churn = 'Yes'
LIMIT 20;


