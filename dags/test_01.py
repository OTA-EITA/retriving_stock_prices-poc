from airflow.decorators import dag, task
from datetime import datetime
import random
from airflow.utils.log.logging_mixin import LoggingMixin


@dag(
    dag_id="random_number_checker",
    start_date=datetime(2024, 1, 1),
    schedule="@daily",
    description="A simple DAG to generate and check random numbers",
    catchup=False,
)
def random_number_checker():
    @task
    def generate_random_number() -> int:
        logger = LoggingMixin().log
        number = random.randint(1, 100)
        logger.info(f"Generated random number: {number}")
        return number

    @task
    def check_even_odd(number):
        logger = LoggingMixin().log
        result = "even" if number % 2 == 0 else "odd"
        logger.info(f"The number {number} is {result}.")

    check_even_odd(generate_random_number())


random_number_checker()
