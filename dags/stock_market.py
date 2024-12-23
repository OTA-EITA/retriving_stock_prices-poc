from airflow.decorators import dag, task
from airflow.hooks.base import BaseHook
from airflow.sensors.base import PokeReturnValue
from airflow.operators.python import PythonOperator
from airflow.providers.docker.operators.docker import DockerOperator
from airflow.providers.slack.notifications.slack_notifier import SlackNotifier
from astro import sql as aql
from astro.files import File
from astro.sql.table import Table, Metadata
from datetime import datetime
import requests
from include.stock_market.tasks import (
    _get_stock_prices,
    _stock_prices,
    _get_formatted_csv,
    _generate_path,
)

SYMBOLS = ["AAPL", "GOOG", "META", "MSFT", "AMZN"]


def create_dag_for_symbol(symbol: str):
    @dag(
        start_date=datetime(2024, 1, 1),
        schedule="@daily",
        max_active_runs=1,
        catchup=False,
        tags=[f"stock_market_{symbol}"],
        dag_id=f"stock_market_{symbol}",
        on_success_callback=SlackNotifier(
            slack_conn_id="slack",
            text=f"The DAG stock_market_{symbol} has succeeded",
            channel="all-オオタエイタ",
        ),
        on_failure_callback=SlackNotifier(
            slack_conn_id="slack",
            text=f"The DAG stock_market_{symbol} has failed",
            channel="all-オオタエイタ",
        ),
    )
    def stock_market():
        @task.sensor(
            task_id=f"is_api_available_{symbol}",
            poke_interval=30,
            timeout=300,
            mode="poke",
        )
        def is_api_available() -> PokeReturnValue:
            api = BaseHook.get_connection("stock_api")
            url = f"{api.host}{api.extra_dejson['endpoint']}"
            response = requests.get(url, headers=api.extra_dejson["headers"])
            condition = response.json()["finance"]["result"] is None
            return PokeReturnValue(is_done=condition, xcom_value=url)

        get_stock_prices = PythonOperator(
            task_id=f"get_stock_prices_{symbol}",
            python_callable=_get_stock_prices,
            op_kwargs={
                "url": f"{{{{ task_instance.xcom_pull(task_ids='is_api_available_{symbol}') }}}}",
                "symbol": symbol,
            },
        )

        stock_prices = PythonOperator(
            task_id=f"stock_prices_{symbol}",
            python_callable=_stock_prices,
            op_kwargs={
                "stock": f"{{{{ task_instance.xcom_pull(task_ids='get_stock_prices_{symbol}') }}}}"
            },
        )

        format_prices = DockerOperator(
            task_id=f"format_prices_{symbol}",
            image="airflow/stock-app",
            container_name=f"format_prices_{symbol}",
            api_version="auto",
            auto_remove=True,
            docker_url="tcp://docker-proxy:2375",
            network_mode="container:spark-master",
            tty=True,
            xcom_all=False,
            mount_tmp_dir=False,
            environment={
                "SPARK_APPLICATION_ARGS": f"{{{{ task_instance.xcom_pull(task_ids='stock_prices_{symbol}') }}}}"
            },
        )

        get_formatted_csv = PythonOperator(
            task_id=f"get_formatted_csv_{symbol}",
            python_callable=_get_formatted_csv,
            op_kwargs={
                "path": f"{{{{ task_instance.xcom_pull(task_ids='stock_prices_{symbol}') }}}}"
            },
        )

        @task(task_id=f"generate_dynamic_path_{symbol}")
        def generate_dynamic_path():
            file_path = _generate_path(symbol)
            return file_path

        load_to_dwh = aql.load_file(
            task_id=f"load_to_dwh_{symbol}",
            input_file=File(
                path=f"{{{{ task_instance.xcom_pull(task_ids='generate_dynamic_path_{symbol}') }}}}",
                conn_id="minio",
            ),
            output_table=Table(
                name=f"stock_market_{symbol.lower()}",
                conn_id="postgres",
                metadata=Metadata(schema="public"),
            ),
        )

        # Pipeline
        (
            is_api_available()
            >> get_stock_prices
            >> stock_prices
            >> format_prices
            >> get_formatted_csv
            >> generate_dynamic_path()
            >> load_to_dwh
        )

    return stock_market()


# Generate a DAG for each symbol
for symbol in SYMBOLS:
    globals()[f"stock_market_{symbol}"] = create_dag_for_symbol(symbol)
