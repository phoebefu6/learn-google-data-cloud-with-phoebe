"""Compare two reports row by row. Then break one on purpose, to prove that this comparison can fail."""
import json
import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

bucket = sys.argv[1]
spark = SparkSession.builder.appName("prove").config("spark.sql.shuffle.partitions", "8").getOrCreate()
before = spark.read.parquet(f"{bucket}/reports/before").cache()
new = spark.read.parquet(f"{bucket}/reports/new").select(before.columns).cache()


def differences(a, b):
    """Rows that are only in a, plus rows that are only in b. Repeated rows count too."""
    return a.exceptAll(b).count() + b.exceptAll(a).count()


def total(report):
    return report.agg(F.sum("value_cents")).first()[0]


# Take one cent from one row and give it to another. The grand total cannot see this.
one, two = new.orderBy("customer_id", "month").limit(2).collect()
is_one = (F.col("customer_id") == one["customer_id"]) & (F.col("month") == one["month"])
is_two = (F.col("customer_id") == two["customer_id"]) & (F.col("month") == two["month"])
cents = F.col("value_cents")
broken = new.withColumn("value_cents", F.when(is_one, cents - 1).when(is_two, cents + 1).otherwise(cents))

proof = {"rows": before.count(), "different": differences(before, new),
         "broken_total_same": total(broken) == total(before), "broken_different": differences(before, broken)}
print(f"{proof['rows']:,} rows compared, {proof['different']} differences")
print("One cent moved on purpose: the grand total is "
      f"{'the same' if proof['broken_total_same'] else 'not the same'}, and {proof['broken_different']} differences were found")
print("PROOF " + json.dumps(proof))
