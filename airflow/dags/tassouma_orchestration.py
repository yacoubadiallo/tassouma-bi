from datetime import datetime, timedelta
from airflow import DAG
from airflow.providers.docker.operators.docker import DockerOperator
from docker.types import Mount

default_args = {
    'owner': 'Yacoub',
    'depends_on_past': False,
    'start_date': datetime(2026, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'tassouma_pipeline_principal',
    default_args=default_args,
    description='Pipeline Master 2 - Ingestion et Transformation Étoile de Tassouma',
    schedule_interval='@daily',
    catchup=False,
) as dag:

    # TASK 1 : Ingestion brute (MySQL -> MinIO -> Postgres Raw)
    task_ingestion = DockerOperator(
        task_id='execution_ingestion_worker',
        image='python:3.11-slim',
        container_name='airflow_task_ingestion_worker',
        api_version='auto',
        auto_remove=True,
        command='sh -c "pip install -r requirements.txt && python ingest.py"',
        docker_url='unix://var/run/docker.sock',
        network_mode='bi_tassouma_network',  # Alignement avec le nom réseau généré par Docker Compose
        mount_tmp_dir=False,                 # Désactive le montage /tmp incompatible avec Windows
        working_dir='/app',
        mounts=[
            Mount(source='C:/Users/bgyvc/Desktop/Bi/ingestion', target='/app', type='bind')
        ],
    )

    # TASK 2 : Transformations dbt (Postgres Raw -> Staging -> Marts)
    task_dbt = DockerOperator(
        task_id='execution_dbt_transformations',
        image='ghcr.io/dbt-labs/dbt-postgres:1.7.3',
        container_name='airflow_task_dbt_worker',
        api_version='auto',
        auto_remove=True,

        command='run',
        docker_url='unix://var/run/docker.sock',
        network_mode='bi_tassouma_network',  # Alignement réseau
        mount_tmp_dir=False,                 # Désactive le montage /tmp
        working_dir='/usr/app/dbt_project',
        environment={
            'DBT_PROFILES_DIR': '/usr/app/dbt_project'
        },
        mounts=[
            Mount(source='C:/Users/bgyvc/Desktop/Bi/dbt_project', target='/usr/app/dbt_project', type='bind')
        ],
    )

    task_ingestion >> task_dbt