"""A thousand order lines arrive late. Spark adds them, and the table remembers how it looked before."""
import json
import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("late-orders").config("spark.sql.session.timeZone", "UTC").getOrCreate()
table = "lake.sales.order_lines"
OLD, LATE = 50_000_000, 1_000

if spark.table(table).where(F.col("line_id") >= OLD).count() == 0:  # never add them twice
    spark.range(OLD, OLD + LATE, 1, 1).select(
        F.col("id").alias("line_id"), F.lit("C-0002").alias("customer_id"), F.lit("PW-0001").alias("part"),
        F.lit(1).cast("int").alias("quantity"), F.lit("2026-11-29 12:00:00").cast("timestamp").alias("ordered_at"),
    ).writeTo(table).append()

# Every change to the table is one snapshot. The newest one is our late orders.
history = spark.sql(f"SELECT date_format(committed_at, 'yyyy-MM-dd HH:mm:ss') AS at, operation, "
                    f"summary['added-records'] AS added FROM {table}.snapshots ORDER BY committed_at").collect()
for h in history:
    print(f"SNAPSHOT {h['at']} UTC  {h['operation']}  added {int(h['added'] or 0):,}")
before = spark.sql(f"SELECT date_format(max(committed_at) - INTERVAL 2 SECONDS, 'yyyy-MM-dd HH:mm:ss') AS at "
                   f"FROM {table}.snapshots").first()["at"]
print("LATE " + json.dumps({"rows_now": spark.table(table).count(), "before": before}))
