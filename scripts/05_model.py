import sqlite3
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

# 1. INPUT: load the fair sample (40,000 links)
con = sqlite3.connect("data/clean/phishing_v2.db")
df = pd.read_sql("SELECT * FROM fair_sample", con)
con.close()

signs = ["has_ip", "has_keyword", "fake_brand", "sensitive_field", "long_code",
         "host_length", "subdomains", "hyphens", "digits"]
X = df[signs]                                   # the questions
y = (df["label"] == "phishing").astype(int)     # the answers: 1 = phishing, 0 = safe

# 2. SPLIT: 80% to learn, 20% for the exam. A website is never in both
splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
learn, exam = next(splitter.split(X, y, groups=df["site"]))
print("Learn:", len(learn), " Exam:", len(exam))

# 3. LEARN and GUESS: one simple rule and two models
guesses = {}
test = X.iloc[exam]
guesses["Simple rule"] = ((test["has_ip"] == 1) | (test["has_keyword"] == 1)
                          | (test["fake_brand"] == 1) | (test["subdomains"] >= 2)).astype(int)

models = {
    "Logistic Regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
    "XGBoost": XGBClassifier(n_estimators=300, max_depth=5, random_state=42),
}
for name, model in models.items():
    model.fit(X.iloc[learn], y.iloc[learn])     # learn
    guesses[name] = model.predict(test)         # guess

# 4. OUTPUT: compare the guesses with the real answers
real = y.iloc[exam].values
rows = []
for name, guess in guesses.items():
    guess = pd.Series(guess).values
    rows.append({
        "method": name,
        "phishing_caught_pct": round(100 * guess[real == 1].mean(), 1),   # recall
        "correct_alarm_pct": round(100 * real[guess == 1].mean(), 1),     # precision
        "safe_wrongly_flagged_pct": round(100 * guess[real == 0].mean(), 1),
    })
result = pd.DataFrame(rows)
result.to_csv("data/clean/dashboard_model.csv", index=False)
print(result.to_string(index=False))

# 5. How good are the 1,000 most suspicious links?
score = models["XGBoost"].predict_proba(test)[:, 1]
top = pd.Series(real, index=score).sort_index(ascending=False).head(1000)
print("\nTop 1,000 links that are really phishing:", int(top.sum()))



# 6. SAVE the trained model, so we don't have to train it again
import os
import joblib
os.makedirs("models", exist_ok=True)
joblib.dump({"model": models["XGBoost"], "signs": signs}, "models/phishing_model.joblib")
print("Model saved in models/phishing_model.joblib")