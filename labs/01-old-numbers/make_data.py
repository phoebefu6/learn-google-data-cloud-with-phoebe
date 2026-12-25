"""Invent Pellworth's order history. The same recipe gives the same rows every time, on any machine."""
import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

bucket, lines = sys.argv[1], int(sys.argv[2])
CUSTOMERS, PARTS, DAYS = 5000, 2000, 364
BIG = "C-0001"  # one shipyard group places about half of all the orders

spark = SparkSession.builder.appName("make-data").getOrCreate()
spark.conf.set("spark.sql.session.timeZone", "UTC")


def pick(salt, n):
    """A number from 0 to n-1 that looks random but depends only on the line number."""
    return F.pmod(F.xxhash64(F.lit(salt), F.col("id")), F.lit(n))


def code(letter, number, width):
    return F.concat(F.lit(letter + "-"), F.lpad(number.cast("string"), width, "0"))


orders = spark.range(0, lines, 1, 32).select(
    F.col("id").alias("line_id"),
    F.when(pick("big", 100) < 50, F.lit(BIG)).otherwise(code("C", pick("customer", CUSTOMERS - 1) + 2, 4)).alias("customer_id"),
    code("PW", pick("part", PARTS) + 1, 4).alias("part"),
    (pick("quantity", 10) + 1).cast("int").alias("quantity"),
    (F.lit(1764547200) + pick("time", DAYS * 86400)).cast("timestamp").alias("ordered_at"),  # from 1 December 2025
)
orders.write.mode("overwrite").parquet(f"{bucket}/raw/order_lines")

regions = F.array(*[F.lit(r) for r in ("Singapore", "Johor", "Batam", "Rayong", "Haiphong")])
spark.range(1, CUSTOMERS + 1, 1, 1).select(
    code("C", F.col("id"), 4).alias("customer_id"),
    F.element_at(regions, (pick("region", 5) + 1).cast("int")).alias("region"),
    (pick("discount", 4) * 5).cast("int").alias("discount_percent"),
).write.mode("overwrite").parquet(f"{bucket}/raw/customers")

spark.range(1, PARTS + 1, 1, 1).select(
    code("PW", F.col("id"), 4).alias("part"),
    ((pick("price", 400) + 5) * 100).cast("long").alias("price_cents"),
).write.mode("overwrite").parquet(f"{bucket}/raw/parts")

print(f"MADE {spark.read.parquet(f'{bucket}/raw/order_lines').count():,} order lines")
