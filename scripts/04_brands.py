import sqlite3
import pandas as pd

# Brand name -> words to search for in the URL
BRANDS = {
    "Facebook": r"facebook",
    "Instagram": r"instagram",
    "WhatsApp": r"whatsapp",
    "Netflix": r"netflix",
    "Amazon": r"amazon(?!aws)",
    "PayPal": r"paypal",
    "Microsoft": r"microsoft|office365|outlook",
    "Apple": r"\bapple|icloud",
    "USPS": r"usps",
    "DHL": r"\bdhl",
    "Coinbase": r"coinbase",
    "MetaMask": r"metamask",
    "Binance": r"binance",
    "Telegram": r"telegram",
    "Steam": r"steamcommunity",
    "Roblox": r"roblox",
    "Wells Fargo": r"wellsfargo",
    "Chase": r"\bchase",
    "Bank of America": r"bankofamerica|\bbofa",
    "CIBC": r"\bcibc",
}

# 1. Load the phishing list. Leave out "clone" pages (student projects)
con = sqlite3.connect("data/clean/phishing_v2.db")
urls = pd.read_sql("""
    SELECT url, host
    FROM all_urls
    WHERE source = 'phishing_list'
      AND url NOT LIKE '%clone%'
""", con)
low = urls["url"].str.lower()

# 2. Search every URL for every brand
found = []
for brand, words in BRANDS.items():
    match = urls[low.str.contains(words, regex=True)].copy()
    match["brand"] = brand
    found.append(match)
found = pd.concat(found)

# 3. Save it as a table, then count with SQL
found.to_sql("url_brands", con, if_exists="replace", index=False)
summary = pd.read_sql("""
    SELECT RANK() OVER (ORDER BY COUNT(DISTINCT host) DESC) AS place,
           brand,
           COUNT(DISTINCT host) AS websites,
           COUNT(*)             AS urls
    FROM url_brands
    GROUP BY brand
    ORDER BY place
""", con)
summary.to_csv("data/clean/dashboard_brands.csv", index=False)
print(summary.to_string(index=False))
con.close()

# 4. Save 100 random rows to check by hand
check = found.sample(100, random_state=42)[["brand", "url"]]
check["url"] = check["url"].str.replace(".", "[.]", regex=False)
check["correct"] = ""
check.to_csv("data/clean/brand_check.csv", index=False)
print("\nSaved brand_check.csv with", len(check), "rows")