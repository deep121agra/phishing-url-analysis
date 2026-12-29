import sqlite3
import pandas as pd
from urls_tools import features

con = sqlite3.connect("data/clean/phishing_v2.db")

for name in ["fair_sample", "all_urls"]:
    # 1. Load the clean URLs
    df = pd.read_csv(f"data/clean/{name}.csv")

    # 2. Turn every URL into columns and join them to the table
    columns = pd.DataFrame([features(url) for url in df["url"]])
    df = pd.concat([df, columns], axis=1)

    # 3. Save the table in the database
    df.to_sql(name, con, if_exists="replace", index=False)
    print(name, "saved:", df.shape)

    # 4. Show the average of each sign for every group
    if name == "fair_sample":
        signs = ["has_path", "has_ip", "has_keyword", "fake_brand", "sensitive_field", "long_code"]
        table = df.groupby(["label", "source"])[signs].mean() * 100
        print(table.round(1).T, "\n")

con.close()