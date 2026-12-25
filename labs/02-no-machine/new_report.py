"""Pellworth's nightly sales report, without the two old settings from 2019. Nothing else has changed."""
import json
import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

bucket = sys.argv[1]
spark = (SparkSession.builder.appName("nightly-report-new")
         .config("spark.sql.shuffle.partitions", "32")
         .config("spark.sql.session.timeZone", "UTC")
         .getOrCreate())

orders = spark.read.parquet(f"{bucket}/raw/order_lines")
parts = spark.read.parquet(f"{bucket}/raw/parts")
customers = spark.read.parquet(f"{bucket}/raw/customers")

# Money stays in whole cents, so two correct runs can never differ by a rounding error.
value = F.expr("quantity * price_cents * (100 - discount_percent) div 100")
report = (orders.join(parts, "part").join(customers, "customer_id")
          .withColumn("month", F.date_format("ordered_at", "yyyy-MM"))
          .groupBy("customer_id", "region", "month")
          .agg(F.count("*").alias("order_lines"), F.sum(value).alias("value_cents")))
report.write.mode("overwrite").parquet(f"{bucket}/reports/new")

# The answers, boiled down to a few numbers that must match the old report exactly.
done = spark.read.parquet(f"{bucket}/reports/new")
row = done.agg(F.count("*"), F.sum("order_lines"), F.sum("value_cents"),
               F.sum(F.xxhash64("customer_id", "region", "month", "order_lines", "value_cents").cast("decimal(38,0)"))).first()
answers = {"rows": row[0], "order_lines": row[1], "value_cents": row[2], "fingerprint": str(row[3])}
print("ANSWERS " + json.dumps(answers))
