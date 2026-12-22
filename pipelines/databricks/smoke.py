"""Verify access to all foundation schemas without changing data."""
import re
import sys
from pyspark.sql import SparkSession

catalog = sys.argv[1]
if not re.fullmatch(r"[a-z][a-z0-9_]*_dev", catalog):
    raise ValueError("Expected a development catalog")
spark = SparkSession.builder.getOrCreate()
for layer in ("bronze", "canonical", "silver", "gold", "metadata", "quarantine"):
    spark.sql(f"DESCRIBE SCHEMA `{catalog}`.`{layer}`").collect()
print("All foundation schemas accessible")
