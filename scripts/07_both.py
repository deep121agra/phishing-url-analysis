import sqlite3
import joblib
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

# 1. INPUT: only the EXAM links. The model has never seen them
con = sqlite3.connect("data/clean/phishing_v2.db")
df = pd.read_sql("SELECT * FROM fair_sample", con)
con.close()
splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
learn, exam = next(splitter.split(df, groups=df["site"]))
df = df.iloc[exam].copy()

# 2. WAY 1: our rules (same points as step 6)
df["rule_score"] = (3 * df["has_ip"] + 3 * df["fake_brand"] + df["sensitive_field"]
                    + df["long_code"] + df["has_keyword"] + (df["subdomains"] >= 2))
df["rules_say"] = df["rule_score"] >= 1

# 3. WAY 2: the saved model
saved = joblib.load("models/phishing_model.joblib")
df["model_score"] = (100 * saved["model"].predict_proba(df[saved["signs"]])[:, 1]).round()
df["model_says"] = df["model_score"] >= 50

# 4. JOIN both ways
df["priority"] = "3. No signs found"
df.loc[df["rules_say"] | df["model_says"], "priority"] = "2. Check next (one says yes)"
df.loc[df["rules_say"] & df["model_says"], "priority"] = "1. Check first (both say yes)"

# 5. OUTPUT
table = df.groupby("priority")["label"].value_counts().unstack(fill_value=0)
table["phishing_pct"] = (100 * table["phishing"] / table.sum(axis=1)).round(1)
table = table.reset_index()
print(table.to_string(index=False))
table.to_csv("data/clean/dashboard_priority.csv", index=False)