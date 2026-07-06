from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    "owner": "jon",
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="dbt_transformations",
    description="Ejecuta las transformaciones DBT (staging + marts) sobre la capa raw",
    schedule="@hourly",
    start_date=datetime(2026, 7, 1),
    catchup=False,
    default_args=default_args,
    tags=["dbt", "weather"],
) as dag:

    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command="dbt run --project-dir /dbt --profiles-dir /dbt",
    )
