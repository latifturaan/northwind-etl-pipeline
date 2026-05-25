# Northwind ETL Pipeline

ETL pipeline to clean, validate, and transform Northwind trade data using Python, Pandas, and PostgreSQL, fully containerized with Docker.

## Tech Stack

- Python 3.11
- Pandas
- SQLAlchemy
- PostgreSQL 16
- Docker & Docker Compose
- uv (Python package manager)

## Pipeline Steps

1. **Extract** – Load raw CSV data
2. **Load to staging** – Create raw table in PostgreSQL
3. **Transform** – Clean column names and standardize date formats
4. **Validate** – Check for nulls, negative quantities, and invalid dates
5. **Error handling** – Separate invalid rows into an error table
6. **Fact table** – Load clean data with primary key constraint

## Data Quality Validations

| Validation | Rejection Reason |
|------------|------------------|
| `orderid IS NULL` | orderid is null |
| `customerid IS NULL` | customerid is null |
| `orderdate < 1990-01-01` | orderdate < 1990 |
| `quantity < 0` | quantity negative |
| `supplierscontacttitle` contains only numbers | invalid supplier title |

## How to Run

```bash
# Clone the repository
git clone https://github.com/latifturaan/northwind-etl-pipeline.git
cd northwind-etl-pipeline

# Start the pipeline
docker compose up
