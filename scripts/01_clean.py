import pandas as pd
from urls_tools import clean, site

# 1. Load the phishing list
with open("data/raw/phishing_list.txt", encoding="utf-8", errors="replace") as f:
    phish = pd.DataFrame({"raw": f.read().splitlines()})
phish["label"] = "phishing"
phish["source"] = "phishing_list"

# 2. Load Kaggle. Leave out the last part, because its labels are swapped
kaggle = pd.read_csv("data/raw/malicious_phish.csv")
kaggle = kaggle.iloc[:555186]
kaggle = kaggle.rename(columns={"url": "raw", "type": "label"})
kaggle = kaggle[kaggle["label"].isin(["benign", "phishing"])]
kaggle["label"] = kaggle["label"].replace("benign", "safe")
kaggle["source"] = "kaggle"

# 3. Put both in one table
df = pd.concat([phish, kaggle], ignore_index=True)
print("Loaded:", len(df))

# 4. Clean every URL and remove the ones we can't use
df["url"] = df["raw"].map(clean)
df = df.dropna(subset=["url"]).drop(columns="raw")
print("After broken URLs removed:", len(df))

# 5. Remove duplicates
df = df.drop_duplicates(["url", "label"])
print("After duplicates removed:", len(df))

# 6. Remove URLs that are marked both safe and phishing
labels = df.groupby("url")["label"].nunique()
df = df[~df["url"].isin(labels[labels > 1].index)]
print("After conflicts removed:", len(df))

# 7. Save all clean URLs. We use these later for brands and hosting
df["site"] = df["url"].map(site)
df.to_csv("data/clean/all_urls.csv", index=False)
print(df.groupby(["source", "label"]).size())

# 8. Make the fair mixture: mix the rows, then keep at most 10 URLs per website
df = df.sample(frac=1, random_state=42)
df = df[df.groupby(["source", "label", "site"]).cumcount() < 10]

fair = pd.concat([
    df[(df["source"] == "phishing_list")].head(10000),
    df[(df["source"] == "kaggle") & (df["label"] == "phishing")].head(10000),
    df[(df["source"] == "kaggle") & (df["label"] == "safe")].head(20000),
])
fair.to_csv("data/clean/fair_sample.csv", index=False)
print("\nFair sample:")
print(fair.groupby(["source", "label"]).size())