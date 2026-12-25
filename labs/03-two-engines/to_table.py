"""Turn Pellworth's loose files into tables that any engine can read. Running it again replaces the rows."""
import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

bucket = sys.argv[1]
spark = SparkSession.builder.appName("to-table").config("spark.sql.session.timeZone", "UTC").getOrCreate()
spark.sql("CREATE NAMESPACE IF NOT EXISTS lake.sales")


def save(name, rows, by_month=None):
    table = f"lake.sales.{name}"
    if spark.catalog.tableExists(table):
        rows.writeTo(table).overwrite(F.lit(True))
    else:
        new = rows.writeTo(table).using("iceberg")
        (new.partitionedBy(F.months(by_month)) if by_month else new).create()
    print(f"TABLE {name}: {spark.table(table).count():,} rows")


save("customers", spark.read.parquet(f"{bucket}/raw/customers"))
save("parts", spark.read.parquet(f"{bucket}/raw/parts"))
save("order_lines", spark.read.parquet(f"{bucket}/raw/order_lines"), by_month="ordered_at")
save("monthly_report", spark.read.parquet(f"{bucket}/reports/new"))  # Spark's own answer, to compare with
