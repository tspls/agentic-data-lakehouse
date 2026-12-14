import duckdb

con = duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs;")
con.execute("""
    CREATE SECRET minio_s3 (
        TYPE S3,
        KEY_ID 'admin',
        SECRET 'password123',
        REGION 'us-east-1',
        ENDPOINT 'localhost:9000',
        URL_STYLE 'path',
        USE_SSL false
    );
""")
df_gold_revenue = con.execute("SELECT * FROM 's3://gold/monthly_revenue.parquet'").df()
