import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv


load_dotenv()


# READ RAW DATA

df_raw = pd.read_csv("data/northwind_errors.csv", encoding="latin-1")
#print("Raw preview:")
#print(df_raw.head())

# CONNECT TO DB
DB_URL = f"postgresql://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}@{os.getenv('DB_HOST')}:5432/{os.getenv('POSTGRES_DB')}"
SCHEMA = "northwind"

# CREATE ENGINE

engine = create_engine(DB_URL)

# CREATE SCHEMA AND RAW TABLE

# CREATE SCHEMA AND RAW TABLE

with engine.connect() as conn:
    conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}"))
    conn.commit()

df_raw.to_sql("tblnorthwind", engine, schema=SCHEMA, if_exists="replace", index=False)
    

# LAND TABLE
df_land = pd.read_sql(f"SELECT * FROM {SCHEMA}.tblnorthwind", engine)

df_land.columns= df_land.columns.str.lower().str.replace(".", "", regex=False)

date_cols = ["orderdate", "requireddate", "shippeddate"]
for col in date_cols:
    if col in df_land.columns:
        df_land[col] = pd.to_datetime(df_land[col], errors="coerce").dt.date

df_land.to_sql("land_tblnorthwind", engine, schema=SCHEMA, if_exists="replace", index=False)
#print("LAND table created")


# VALIDATION

raw_count = pd.read_sql(f"SELECT COUNT(*) FROM {SCHEMA}.tblnorthwind", engine).iloc[0, 0]
land_count = pd.read_sql(f"SELECT COUNT(*) FROM {SCHEMA}.land_tblnorthwind", engine).iloc[0, 0]
#print(f"Raw Count: {raw_count} and Land Count: {land_count}")


# ERROR and FACT TABLES

with engine.begin() as conn:
    conn.execute(text(f"DROP TABLE IF EXISTS {SCHEMA}.tblnorthwind_error"))
    conn.execute(text(f"DROP TABLE IF EXISTS {SCHEMA}.fct_tblnorthwind"))

    conn.execute(text(f"""
        CREATE TABLE {SCHEMA}.tblnorthwind_error AS
        SELECT *, CAST(NULL AS TEXT) AS error_reason
        FROM {SCHEMA}.land_tblnorthwind
        WHERE 1=0
    """))

    conn.execute(text(f"""
        INSERT INTO {SCHEMA}.tblnorthwind_error
        SELECT *,
            CASE
                WHEN orderid IS NULL THEN 'orderid is null'
                WHEN customerid IS NULL THEN 'customerid is null'
                WHEN orderdate < DATE '1990-01-01' THEN 'orderdate < 1990'
                WHEN quantity < 0 THEN 'quantity negative'
                WHEN supplierscontacttitle ~ '^[0-9]+$' THEN 'invalid supplier title'
            END AS error_reason
        FROM {SCHEMA}.land_tblnorthwind
        WHERE orderid IS NULL
        OR customerid IS NULL
        OR orderdate < DATE '1990-01-01'
        OR quantity < 0
        OR supplierscontacttitle ~ '^[0-9]+$'
    """))
    print("Error table created and populated")
    
    conn.execute(text(f"""
        CREATE TABLE {SCHEMA}.fct_tblnorthwind AS
        SELECT l.*, CURRENT_DATE AS load_date
        FROM {SCHEMA}.land_tblnorthwind l
        WHERE NOT EXISTS (
            SELECT 1 FROM {SCHEMA}.tblnorthwind_error e
            WHERE e.orderid IS NOT DISTINCT FROM l.orderid
            AND e.productid IS NOT DISTINCT FROM l.productid
        )
        """))
    print("FACT table created")


    conn.execute(text(f"""
        ALTER TABLE {SCHEMA}.fct_tblnorthwind
        ADD CONSTRAINT pk_fct_tblnorthwind PRIMARY KEY (orderid, productid)
"""))
    print("Primary key added")
print("✅ PIPELINE COMPLETED SUCCESSFULLY")