"""
==========================================================
Business Directory Cleaning Pipeline
Author: ChatGPT
Purpose:
    Clean Master_Business_Directory.xlsx
    for Power BI Dashboarding
==========================================================
"""

import pandas as pd
import numpy as np
import re
from pathlib import Path

# -------------------------------------------------------
# Configuration
# -------------------------------------------------------

INPUT_FILE = "Master_Business_Directory.xlsx"
OUTPUT_FILE = "Business_Directory_Cleaned.xlsx"

# -------------------------------------------------------
# Load Data
# -------------------------------------------------------

df = pd.read_excel(INPUT_FILE)

# -------------------------------------------------------
# Standardize Column Names
# -------------------------------------------------------

df.columns = (
    df.columns
      .str.strip()
      .str.lower()
      .str.replace("/", "_", regex=False)
      .str.replace(" ", "_")
)

# Rename misleading column
df.rename(columns={
    "address_location": "price_range"
}, inplace=True)

# -------------------------------------------------------
# Remove Completely Empty Rows
# -------------------------------------------------------

df.dropna(how="all", inplace=True)

# -------------------------------------------------------
# Remove Duplicate Businesses
# -------------------------------------------------------

df["business_name"] = (
    df["business_name"]
      .astype(str)
      .str.strip()
)

df.drop_duplicates(
    subset=["business_name", "main_category"],
    keep="first",
    inplace=True
)

# -------------------------------------------------------
# Trim Spaces
# -------------------------------------------------------

text_cols = df.select_dtypes(include="object").columns

for col in text_cols:
    df[col] = (
        df[col]
        .astype(str)
        .str.strip()
        .replace({
            "nan": np.nan,
            "None": np.nan,
            "": np.nan
        })
    )

# -------------------------------------------------------
# Clean Rating
# -------------------------------------------------------

df["rating"] = (
    df["rating"]
      .astype(str)
      .str.extract(r"(\d+\.?\d*)")[0]
)

df["rating"] = pd.to_numeric(
    df["rating"],
    errors="coerce"
)

df.loc[
    (df["rating"] < 0) |
    (df["rating"] > 5),
    "rating"
] = np.nan

# -------------------------------------------------------
# Clean Review Count
# -------------------------------------------------------

df["review_count"] = (
    df["review_count"]
      .astype(str)
      .str.replace(",", "", regex=False)
      .str.extract(r"(\d+)")[0]
)

df["review_count"] = pd.to_numeric(
    df["review_count"],
    errors="coerce"
)

df["review_count"] = (
    df["review_count"]
    .fillna(0)
    .astype(int)
)

# -------------------------------------------------------
# Clean Website Column
# -------------------------------------------------------

df["has_website"] = (
    df["has_website"]
      .str.title()
)

valid_urls = df["website_url"].astype(str).str.startswith(("http://", "https://"))

df.loc[~valid_urls, "website_url"] = np.nan

df.loc[
    df["website_url"].isna(),
    "has_website"
] = "No"

df.loc[
    df["website_url"].notna(),
    "has_website"
] = "Yes"

# -------------------------------------------------------
# Contact Number Cleaning
# -------------------------------------------------------

def clean_phone(x):

    if pd.isna(x):
        return np.nan

    x = re.sub(r"\D", "", str(x))

    if len(x) >= 10:
        return x[-10:]

    return np.nan


df["contact_number"] = df["contact_number"].apply(clean_phone)

# -------------------------------------------------------
# Standardize Categories
# -------------------------------------------------------

for col in ["main_category", "specific_type"]:

    df[col] = (
        df[col]
          .str.title()
          .str.replace(r"\s+", " ", regex=True)
    )

# -------------------------------------------------------
# Clean Business Name
# -------------------------------------------------------

df["business_name"] = (
    df["business_name"]
      .str.replace(r"\s+", " ", regex=True)
      .str.title()
)

# -------------------------------------------------------
# Price Range Extraction
# -------------------------------------------------------

price_pattern = r"₹\s*(\d+)\D+(\d+)"

prices = df["price_range"].str.extract(price_pattern)

df["price_min"] = pd.to_numeric(prices[0], errors="coerce")
df["price_max"] = pd.to_numeric(prices[1], errors="coerce")

df["average_price"] = (
    df[["price_min", "price_max"]]
    .mean(axis=1)
)

# -------------------------------------------------------
# Rating Groups
# -------------------------------------------------------

df["rating_group"] = pd.cut(
    df["rating"],
    bins=[0, 2, 3, 4, 5],
    labels=[
        "Poor",
        "Average",
        "Good",
        "Excellent"
    ]
)

# -------------------------------------------------------
# Review Groups
# -------------------------------------------------------

df["review_group"] = pd.cut(
    df["review_count"],
    bins=[-1, 50, 200, 500, 100000],
    labels=[
        "Low",
        "Medium",
        "High",
        "Very High"
    ]
)

# -------------------------------------------------------
# Website Flag
# -------------------------------------------------------

df["website_available"] = np.where(
    df["website_url"].notna(),
    1,
    0
)

# -------------------------------------------------------
# Contact Flag
# -------------------------------------------------------

df["contact_available"] = np.where(
    df["contact_number"].notna(),
    1,
    0
)

# -------------------------------------------------------
# Business ID
# -------------------------------------------------------

df.insert(
    0,
    "business_id",
    range(1, len(df) + 1)
)

# -------------------------------------------------------
# Data Quality Score
# -------------------------------------------------------

required = [
    "business_name",
    "main_category",
    "rating",
    "review_count"
]

df["quality_score"] = (
    df[required]
    .notna()
    .sum(axis=1)
)

# -------------------------------------------------------
# Sort
# -------------------------------------------------------

df.sort_values(
    by=[
        "main_category",
        "business_name"
    ],
    inplace=True
)

df.reset_index(drop=True, inplace=True)

# -------------------------------------------------------
# Export
# -------------------------------------------------------

df.to_excel(
    OUTPUT_FILE,
    index=False
)

print("=" * 60)
print("Cleaning Completed Successfully")
print(f"Rows : {len(df):,}")
print(f"Columns : {len(df.columns)}")
print(f"Output : {OUTPUT_FILE}")
print("=" * 60)