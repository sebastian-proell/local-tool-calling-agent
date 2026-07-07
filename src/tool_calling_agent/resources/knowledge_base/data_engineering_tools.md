# Data Engineering Tools Overview

## Core Concepts
- **ETL vs ELT**: Extract, Transform, Load vs Extract, Load, Transform
- **Data Modeling**: Star schema, snowflake schema, data vault
- **Data Warehousing**: Centralized storage for analytics (BigQuery, Snowflake, Redshift, DuckDB)

## Popular Tools in 2025/2026
- **dbt (data build tool)**: Transform data in the warehouse using SQL + Jinja
- **Apache Airflow**: Workflow orchestration with DAGs
- **Dagster**: Modern data orchestration with asset-based approach
- **Prefect**: Simple and powerful workflow orchestration
- **Databricks**: Unified analytics platform with Spark and Delta Lake
- **DuckDB**: In-process analytical database, excellent for local development

## Modern Stack Example
A typical modern data stack:
1. Ingestion: Fivetran, Airbyte, or custom Python scripts
2. Storage: Cloud data warehouse or lakehouse (Iceberg, Delta, Hudi)
3. Transformation: dbt
4. Orchestration: Airflow / Dagster / Prefect
5. BI & Serving: Power BI, Tableau, Metabase, or embedded analytics

## Local Development Tip
You can run a full data stack locally using:
- DuckDB as warehouse
- dbt-duckdb adapter
- Airflow or Dagster in Docker
- Streamlit or Gradio for simple dashboards

This setup is perfect for learning and prototyping before moving to the cloud.
