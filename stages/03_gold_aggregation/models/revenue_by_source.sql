SELECT
    source_type,
    DATE_TRUNC('month', date)::DATE AS month,
    COUNT(*) AS transaction_count,
    ROUND(SUM(amount_sek), 2) AS total_revenue_sek
FROM 's3://silver/transactions.parquet'
GROUP BY source_type, month
ORDER BY month DESC, total_revenue_sek DESC
