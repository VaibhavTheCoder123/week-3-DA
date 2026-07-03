import os
import glob
import pandas as pd
import numpy as np

# =====================================================
# CONFIGURATION
# =====================================================

RAW_FOLDER = "Raw_Data"
OUTPUT_FOLDER = "Output"

OUTPUT_FILE = os.path.join(
    OUTPUT_FOLDER,
    "Master_Business_Dataset.xlsx"
)

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# =====================================================
# COLUMN MAPPING
# =====================================================

COLUMN_MAPPING = {
    "OSrXXb": "Business Name",
    "rllt__details": "Description",
    "yi40Hd": "Rating",
    "RDApEe": "Reviews",
    "rllt__details 2": "Service Info",
    "rllt__details 3": "Additional Info",
    "rllt__details 4": "Business Type",
    "ncRHuf": "Address",
    "r3PLsf": "Category From Google",
    "ncRHuf 2": "Extra Address",
    "wA1Bge src": "Image URL"
}

# =====================================================
# READ ALL FILES
# =====================================================

files = glob.glob(os.path.join(RAW_FOLDER, "*.csv"))

if len(files) == 0:
    print("No CSV files found.")
    exit()

all_data = []

print("="*60)
print("READING FILES")
print("="*60)

for file in files:

    print(f"Reading : {os.path.basename(file)}")

    try:
        df = pd.read_csv(file)

    except UnicodeDecodeError:
        df = pd.read_csv(file, encoding="latin1")

    # Rename columns
    df.rename(columns=COLUMN_MAPPING, inplace=True)

    # Category from filename
    category = os.path.basename(file)

    category = os.path.splitext(category)[0]

    df["Category"] = category

    all_data.append(df)

# =====================================================
# MERGE
# =====================================================

df = pd.concat(all_data, ignore_index=True)

print(f"\nTotal Rows : {len(df)}")

# =====================================================
# REMOVE EMPTY COLUMNS
# =====================================================

df.dropna(axis=1, how="all", inplace=True)

# =====================================================
# REMOVE EMPTY ROWS
# =====================================================

df.dropna(how="all", inplace=True)

# =====================================================
# CLEAN STRINGS
# =====================================================

def clean_text(text):

    if pd.isna(text):
        return np.nan

    text = str(text)

    replacements = {
        "Â·": "",
        "â€¢": "",
        "•": "",
        "Â": "",
        "\n": " ",
        "\r": "",
        "\t": " ",
        "  ": " "
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    return text.strip()

for col in df.columns:

    if df[col].dtype == object:

        df[col] = df[col].apply(clean_text)

# =====================================================
# REMOVE USELESS COLUMNS
# =====================================================

REMOVE_COLUMNS = [
    "Image URL",
    "Extra Address",
    "Service Info",
    "Additional Info"
]

for col in REMOVE_COLUMNS:

    if col in df.columns:

        df.drop(columns=col, inplace=True)

# =====================================================
# STANDARDIZE TEXT
# =====================================================

for col in ["Business Name", "Address", "Business Type", "Category"]:

    if col in df.columns:

        df[col] = df[col].astype(str).str.strip()

# =====================================================
# CONVERT RATING
# =====================================================

if "Rating" in df.columns:

    df["Rating"] = pd.to_numeric(
        df["Rating"],
        errors="coerce"
    )

# =====================================================
# REMOVE DUPLICATES
# =====================================================

before = len(df)

df.drop_duplicates(
    subset=["Business Name", "Address"],
    inplace=True
)

after = len(df)

print(f"Duplicates Removed : {before-after}")

# =====================================================
# CREATE BUSINESS ID
# =====================================================

df.insert(
    0,
    "Business ID",
    [
        f"SAH{str(i).zfill(6)}"
        for i in range(1, len(df)+1)
    ]
)

# =====================================================
# ADD FUTURE COLUMNS
# =====================================================

future_columns = [

    "Website",

    "Website Available",

    "Phone",

    "Email",

    "Latitude",

    "Longitude",

    "Google Maps URL",

    "Verified",

    "Last Checked"

]

for col in future_columns:

    if col not in df.columns:

        df[col] = ""

# =====================================================
# SORT
# =====================================================

df.sort_values(
    by="Business Name",
    inplace=True
)

df.reset_index(
    drop=True,
    inplace=True
)

# =====================================================
# SAVE
# =====================================================

df.to_excel(
    OUTPUT_FILE,
    index=False
)

print("\n"+"="*60)
print("DONE")
print("="*60)

print(f"Rows : {len(df)}")

print(f"Columns : {len(df.columns)}")

print(f"Saved : {OUTPUT_FILE}")