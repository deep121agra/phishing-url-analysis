import sqlite3
import pandas as pd

# 1. INPUT: load the fair sample (40,000 links)
con = sqlite3.connect("data/clean/phishing_v2.db")
df = pd.read_sql("SELECT * FROM fair_sample", con)
con.close()

# 2. RULES: sign, points, reason
df["many_subdomains"] = (df["subdomains"] >= 2).astype(int)
rules = [
    ("has_ip", 3, "Uses an IP address instead of a name"),
    ("fake_brand", 3, "Uses a brand name but is not the real website"),
    ("sensitive_field", 1, "Carries a field like email or token"),
    ("long_code", 1, "Has a very long random code"),
    ("has_keyword", 1, "Uses a word like login or bank"),
    ("many_subdomains", 1, "Has two or more subdomains"),
]

# 3. SCORE: add the points and write the reasons
df["score"] = 0
df["reasons"] = ""
for sign, points, reason in rules:
    df["score"] += df[sign] * points
    df.loc[df[sign] == 1, "reasons"] += reason + "; "

# 4. LEVEL: 3 or more = High, 1 or 2 = Medium, 0 = No signs found
df["level"] = "No signs found"
df.loc[df["score"] >= 1, "level"] = "Medium"
df.loc[df["score"] >= 3, "level"] = "High"
df.loc[df["score"] == 0, "reasons"] = "No warning signs in the address"

# 5. OUTPUT: out of 100 links in each group, how many are in each level?
order = ["High", "Medium", "No signs found"]
summary = pd.crosstab(df["label"], df["level"], normalize="index")[order] * 100
summary = summary.round(1).reset_index()
print(summary.to_string(index=False))

# If a link is High, how often is it really phishing?
high = df[df["level"] == "High"]
print("\nHigh links:", len(high),
      "| really phishing:", round(100 * (high["label"] == "phishing").mean(), 1), "%")

summary.to_csv("data/clean/dashboard_risk_summary.csv", index=False)
df[["label", "host", "score", "level", "reasons"]].to_csv("data/clean/dashboard_risk.csv", index=False)