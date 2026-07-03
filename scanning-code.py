import pandas as pd
import requests
import time
from tqdm import tqdm
from duckduckgo_search import DDGS

INPUT_FILE = "book1.xlsx"
OUTPUT_FILE = "restaurants_with_websites.xlsx"

# Read Excel
df = pd.read_excel(INPUT_FILE)

# Create columns if not present
new_cols = [
    "Website",
    "Website Available",
    "Website Source"
]

for col in new_cols:
    if col not in df.columns:
        df[col] = ""

ddgs = DDGS()

def find_official_website(name, address):
    query = f"{name} {address} official website"

    try:
        results = list(ddgs.text(query, max_results=5))

        for result in results:

            url = result.get("href", "")

            if not url:
                continue

            # Ignore directory/social websites
            blocked = [
                "zomato",
                "swiggy",
                "justdial",
                "sulekha",
                "tripadvisor",
                "facebook",
                "instagram",
                "linkedin",
                "youtube",
                "magicpin",
                "eazydiner"
            ]

            if any(site in url.lower() for site in blocked):
                continue

            return url

    except Exception:
        pass

    return ""

for index, row in tqdm(df.iterrows(), total=len(df)):

    # Skip processed rows
    if str(row["Website"]).strip():
        continue

    name = str(row["Name"])
    address = str(row["Address"])

    website = find_official_website(name, address)

    if website:
        df.at[index, "Website"] = website
        df.at[index, "Website Available"] = "Yes"
        df.at[index, "Website Source"] = "DuckDuckGo"

    else:
        df.at[index, "Website Available"] = "No"

    # Auto Save Every 20 Rows
    if index % 20 == 0:
        df.to_excel(OUTPUT_FILE, index=False)

    time.sleep(1)

df.to_excel(OUTPUT_FILE, index=False)

print("Done!")