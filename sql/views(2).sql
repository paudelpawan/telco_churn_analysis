
CREATE OR REPLACE VIEW vw_telco_scores_with_deciles AS
SELECT
  t.*,
  NTILE(10) OVER (ORDER BY churn_score DESC) AS risk_decile   -- 1=highest risk
FROM vw_telco_customer_scores t;

-- Decile performance: how many actual churners in each decile?
CREATE OR REPLACE VIEW vw_kpi_by_decile AS
SELECT
  risk_decile,
  COUNT(*) AS customers,
  SUM(Churn='Yes') AS actual_churners,
  ROUND(AVG(churn_score)*100,2) AS avg_score_pct,
  ROUND(SUM(Churn='Yes')/COUNT(*)*100,2) AS actual_churn_rate_pct
FROM vw_telco_scores_with_deciles
GROUP BY risk_decile
ORDER BY risk_decile;

-- Contract x Decile matrix
CREATE OR REPLACE VIEW vw_kpi_contract_decile AS
SELECT
  Contract,
  risk_decile,
  COUNT(*) AS customers,
  SUM(Churn='Yes') AS actual_churners,
  ROUND(AVG(churn_score)*100,2) AS avg_score_pct
FROM vw_telco_scores_with_deciles
GROUP BY Contract, risk_decile
ORDER BY Contract, risk_decile;

