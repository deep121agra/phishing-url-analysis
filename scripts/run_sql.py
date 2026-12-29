import sqlite3
import pandas as pd

con = sqlite3.connect("data/clean/phishing_v2.db")

# Read the SQL file and split it into separate queries
with open("scripts/03_compare.sql", encoding="utf-8") as f:
    queries = [q for q in f.read().split(";") if q.strip()]

# Run each query, show the answer and save it for the dashboard
for number, query in enumerate(queries, start=1):
    answer = pd.read_sql(query, con)
    answer.to_csv(f"data/clean/dashboard_q{number}.csv", index=False)
    print(f"\nQ{number}")
    print(answer.to_string(index=False))

con.close()