
import pandas as pd
from pathlib import Path

# File paths
raw_path = Path("data/raw/focus_sample_10000.csv")
output_path = Path("data/processed/finopsflow_cleaned.csv")
log_path = Path("data/processed/cleaning_log.txt")

# Load original dataset
df = pd.read_csv(raw_path)

original_rows = len(df)
original_columns = len(df.columns)

print("Original dataset:", df.shape)

# 1. Remove completely duplicated rows
duplicate_count = df.duplicated().sum()
df = df.drop_duplicates()

# 2. Remove columns that contain no data
empty_columns = df.columns[df.isnull().all()].tolist()
df = df.drop(columns=empty_columns)

# 3. Convert date columns into datetime format
date_columns = [
    "BillingPeriodStart",
    "BillingPeriodEnd",
    "ChargePeriodStart",
    "ChargePeriodEnd"
]

date_errors = {}

for column in date_columns:
    if column in df.columns:
        original_non_null = df[column].notna().sum()

        df[column] = pd.to_datetime(
            df[column],
            errors="coerce",
            utc=True
        )

        date_errors[column] = (
            original_non_null - df[column].notna().sum()
        )

# 4. Convert cost and quantity fields to numeric
numeric_columns = [
    "BilledCost",
    "EffectiveCost",
    "ContractedCost",
    "ContractedUnitPrice",
    "ListCost",
    "ListUnitPrice",
    "ConsumedQuantity",
    "PricingQuantity"
]

numeric_errors = {}

for column in numeric_columns:
    if column in df.columns:
        original_non_null = df[column].notna().sum()

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        numeric_errors[column] = (
            original_non_null - df[column].notna().sum()
        )

# 5. Save cleaned dataset
df.to_csv(output_path, index=False)

# 6. Create cleaning log
with open(log_path, "w", encoding="utf-8") as log:
    log.write("FINOPSFLOW DATA CLEANING LOG\n")
    log.write("============================\n\n")

    log.write(f"Original rows: {original_rows}\n")
    log.write(f"Original columns: {original_columns}\n")
    log.write(f"Duplicate rows removed: {duplicate_count}\n")
    log.write(f"Completely empty columns removed: {empty_columns}\n")
    log.write(f"Final rows: {len(df)}\n")
    log.write(f"Final columns: {len(df.columns)}\n\n")

    log.write("Date conversion errors:\n")
    log.write(str(date_errors) + "\n\n")

    log.write("Numeric conversion errors:\n")
    log.write(str(numeric_errors) + "\n\n")

    log.write("Missing values after cleaning:\n")
    log.write(df.isnull().sum().to_string())

print("\n========== CLEANING COMPLETED ==========")
print("Final dataset shape:", df.shape)
print("Removed empty columns:", empty_columns)
print("Duplicate rows removed:", duplicate_count)
print("Cleaned dataset saved:", output_path)
print("Cleaning log saved:", log_path)
