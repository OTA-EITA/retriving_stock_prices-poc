from pyspark.sql import SparkSession
import os


def create_spark_session(app_name: str):
    print(f"SPARK_APPLICATION_ARGS: {os.getenv('SPARK_APPLICATION_ARGS')}")

    # Create a SparkSession
    spark = (
        SparkSession.builder.appName(app_name)
        .config("fs.s3a.access.key", os.getenv("AWS_ACCESS_KEY_ID", "minio"))
        .config("fs.s3a.secret.key", os.getenv("AWS_SECRET_ACCESS_KEY", "minio123"))
        .config("fs.s3a.endpoint", os.getenv("ENDPOINT", "http://localhost:9000"))
        .config("fs.s3a.connection.ssl.enabled", "false")
        .config("fs.s3a.path.style.access", "true")
        .getOrCreate()
    )
    # Read the JSON file
    df = spark.read.option("multiLine", "true").json(
        f"s3a://{os.getenv('SPARK_APPLICATION_ARGS')}/prices.json"
    )
    df.show()  # For debugging
    return df
