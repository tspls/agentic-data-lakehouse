INSTALL httpfs;
LOAD httpfs;
CREATE SECRET minio_s3 (
    TYPE S3,
    KEY_ID 'admin',
    SECRET 'password123',
    REGION 'us-east-1',
    ENDPOINT 'minio:9000',
    URL_STYLE 'path',
    USE_SSL false
);
CREATE OR REPLACE VIEW monthly_revenue AS
SELECT * FROM 's3://gold/monthly_revenue.parquet';
