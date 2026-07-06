from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    "owner": "jon",
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="weather_elt_pipeline",
    description="ELT horario: ingesta Open-Meteo -> staging -> tests -> marts",
    schedule="@hourly",
    start_date=datetime(2026, 7, 1),
    catchup=False,
    default_args=default_args,
    tags=["weather", "dbt", "elt"],
) as dag:

    ingest_weather = BashOperator(
        task_id="ingest_weather",
        bash_command="python /ingestion/first_ingestion.py",
    )

    dbt_staging = BashOperator(
        task_id="dbt_staging",
        bash_command="dbt run --select staging.* --project-dir /dbt --profiles-dir /dbt",
    )

    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command="dbt test --select staging.* --project-dir /dbt --profiles-dir /dbt",
    )

    dbt_marts = BashOperator(
        task_id="dbt_marts",
        bash_command="dbt run --select marts.* --project-dir /dbt --profiles-dir /dbt",
    )

    ingest_weather >> dbt_staging >> dbt_test >> dbt_marts
