import pandas as pd
import numpy as np



input_file = "data/raw_kitchen_pnl.xlsx"

df = pd.read_excel(input_file)

print("Initial Data Preview:")
print(df.head())


# Use first row as header
df.columns = df.iloc[0]
df = df.iloc[1:].reset_index(drop=True)

# Clean column names
df.columns = (
    df.columns
    .astype(str)
    .str.strip()
)

# Remove fully empty rows--------------
df.dropna(how="all", inplace=True)


# Conver columns to numeric
numeric_columns = [
    "NET REVENUE",
    "GROSS MARGIN",
    "KITCHEN EBITDA",
    "ORDER COUNT",
    "VARIANCE"
]

for column in numeric_columns:

    if column not in df.columns:
        continue

    df[column] = (
        df[column]
        .astype(str)
        .str.replace(",", "", regex=False)
        .str.replace("%", "", regex=False)
    )

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )


# Create KPI columns
if {"GROSS MARGIN", "NET REVENUE"}.issubset(df.columns):

    df["GM_PERCENT"] = (
        df["GROSS MARGIN"] / df["NET REVENUE"]
    ) * 100


if {"KITCHEN EBITDA", "NET REVENUE"}.issubset(df.columns):

    df["EBITDA_PERCENT"] = (
        df["KITCHEN EBITDA"] / df["NET REVENUE"]
    ) * 100


# Create variance buckets
if "VARIANCE" in df.columns:

    variance_bins = [
        -999999,
        0,
        10000,
        20000,
        30000,
        50000,
        999999999
    ]

    variance_labels = [
        "Negative",
        "0-10K",
        "10K-20K",
        "20K-30K",
        "30K-50K",
        "50K+"
    ]

    df["VARIANCE_BUCKET"] = pd.cut(
        df["VARIANCE"],
        bins=variance_bins,
        labels=variance_labels
    )


# Create EBITDA category
if "KITCHEN EBITDA" in df.columns:

    df["EBITDA_CATEGORY"] = np.where(
        df["KITCHEN EBITDA"] >= 0,
        "Positive EBITDA",
        "Negative EBITDA"
    )


# Save cleaned data
output_file = "data/cleaned_kitchen_pnl.csv"

df.to_csv(output_file, index=False)

print("\nData cleaned successfully.")
print(f"Cleaned file saved at: {output_file}")

print("\nFinal Dataset Preview:")
print(df.head())