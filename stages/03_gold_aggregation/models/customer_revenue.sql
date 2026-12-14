SELECT
    customer,
    COUNT(*) AS transaction_count,
    ROUND(SUM(amount_sek), 2) AS total_revenue_sek,
    MIN(date) AS first_transaction,
    MAX(date) AS last_transaction
FROM 's3://silver/transactions.parquet'
GROUP BY customer
ORDER BY total_revenue_sek DESC
