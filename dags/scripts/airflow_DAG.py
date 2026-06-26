from airflow import DAG
from airflow.providers.standard.operators.empty import EmptyOperator
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator
from datetime import datetime,timedelta

default_args = {
   'owner': 'airflow',
   'depends_on_past': False,
   'retries': 0
}

dag=DAG(
    dag_id='airflow_DAG',
    default_args=default_args,
    start_date=datetime(2026,6,9),
    catchup=False,
    #schedule_interval='*/3 * * * *', #every 3 minutes
    )
    
t1 = BashOperator(
    task_id = 'Bash_task',
    bash_command = 'python $AIRFLOW_HOME/dags/scripts/airflow_ETL.py',
    dag = dag
    )
    
t1