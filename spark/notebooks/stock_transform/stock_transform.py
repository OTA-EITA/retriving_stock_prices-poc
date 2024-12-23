from pyspark.sql.functions import (
    explode,
    arrays_zip,
    from_unixtime,
    col,
    monotonically_increasing_id,
)
from pyspark.sql.types import DateType
import os
from utils import create_spark_session


def app():
    df = create_spark_session("FormatStock")

    # Extract timestamp as an exploded array
    timestamps_array = df.select(
        explode(col("timestamp")).alias("ts_index")
    ).withColumn("row_id", monotonically_increasing_id())
    timestamps_array.show()  # Debugging timestamps

    # Extract and explode the quote array
    quotes = df.select(col("indicators.quote").getItem(0).alias("quote"))
    quotes.show()  # Debugging quotes

    exploded = quotes.select(
        explode(
            arrays_zip(
                col("quote.low"),
                col("quote.high"),
                col("quote.close"),
                col("quote.open"),
                col("quote.volume"),
            )
        ).alias("zipped")
    ).withColumn("row_id", monotonically_increasing_id())
    exploded.show()  # Debugging exploded data

    # Join exploded data with timestamps
    final_df = exploded.join(timestamps_array, on="row_id").select(
        col("ts_index").alias("timestamp"),
        col("zipped.low").alias("low"),
        col("zipped.high").alias("high"),
        col("zipped.close").alias("close"),
        col("zipped.open").alias("open"),
        col("zipped.volume").alias("volume"),
    )
    final_df.show()  # Debugging final_df

    # Add a date column
    final_df = final_df.withColumn("date", from_unixtime("timestamp").cast(DateType()))
    final_df.show()  # Debugging final_df with date

    # Write the result to MinIO in CSV format
    output_path = f"s3a://{os.getenv('SPARK_APPLICATION_ARGS')}/formatted_prices"
    final_df.write.mode("overwrite").option("header", "true").csv(output_path)
    print(f"Data successfully written to {output_path}")


app()
