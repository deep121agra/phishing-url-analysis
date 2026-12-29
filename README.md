# Phishing URL Analysis

![Python](https://img.shields.io/badge/Python-3-blue?logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-SQLite-blue?logo=sqlite&logoColor=white)
![Model](https://img.shields.io/badge/Model-XGBoost-blue)
![Dashboard](https://img.shields.io/badge/Dashboard-Streamlit-blue?logo=streamlit&logoColor=white)

**How do phishing links differ from safe links, and which ones should a security team check first?**

I compared phishing and safe web addresses from two public sources, 1.1 million links after cleaning. The project reads only the text of each address. No link is ever opened.

![Dashboard, page 1](images/page1.png)

## Contents

- [Key findings](#key-findings)
- [Problem](#problem)
- [Data sources](#data-sources)
- [How it works](#how-it-works)
- [Model results](#model-results)
- [Project structure](#project-structure)
- [How to run it](#how-to-run-it)
- [Limitations](#limitations)
- [Next steps](#next-steps)
- [Author](#author)

## Key findings

| Finding | What to do |
|---|---|
| Login-type words appear in **19.6%** of phishing links and **1.1%** of safe links | Check these links first |
| **15 hosting domains** hold about 20% of the phishing list | Look closer at links on free hosting services |
| `/login_to_facebook.html` appears on **803 websites** with 803 different main domains | Block the page name, after checking that no real page uses it |
| **Facebook** is copied on the most websites (8,219) of the 20 brands I searched for | Brands should watch for fake sites that use their name |
| When simple rules and a model both flag a link, **92.2%** are phishing | Put these links at the top of the list |

The [analysis notebook](notebooks/phishing_analysis.ipynb) shows every question with its chart and what it means.

![Dashboard, page 3](images/page3.png)

## Problem

Security teams get more suspicious links than they can check. This project answers:

1. Which signs are more common in phishing links than in safe links?
2. Which domain endings and hosting services appear most in phishing?
3. Is the same fake page copied on many websites?
4. Which brands are copied most?
5. Can rules and a model together show which links to check first?

## Data sources

| Source | Used for |
|---|---|
| [Phishing.Database](https://github.com/Phishing-Database/Phishing.Database) | Main phishing links |
| [Malicious URLs dataset, Kaggle](https://www.kaggle.com/datasets/sid321axn/malicious-urls-dataset) | Safe links and a second set of phishing links |

## How it works

### 1. Clean

| After this filter | Links left |
|---|---|
| Both files joined | 1,125,246 |
| Broken links removed | 1,125,238 |
| Repeated links removed | 1,106,314 |
| Links marked both safe and phishing removed | 1,106,310 |

**A data problem I found:** the last 96,005 rows of the Kaggle file seem to have swapped labels. Wikipedia pages were marked as phishing, and 46.7% of the "safe" links had words like login or paypal, against 0.1% in the rest of the file. I left these rows out before the analysis.

### 2. Make two tables

| Table | Links | Used for |
|---|---|---|
| `all_urls` | 1,106,310 | Counting: which hosts, pages and brands appear most |
| `fair_sample` | 40,000 | Comparing: half phishing, half safe, at most 10 links per website from each source and label |

### 3. Turn each link into columns

| Column | Meaning |
|---|---|
| `has_keyword` | Has a word like login, verify or bank |
| `fake_brand` | Uses a brand name, but is not the brand's real website |
| `has_ip` | Uses an IP address instead of a name |
| `sensitive_field` | Carries a field like email or token |
| `long_code` | Has a very long random code |
| `host_length`, `subdomains`, `hyphens`, `digits` | The shape of the website name |

### 4. Analyse, score and rank

SQL answers the questions. Then points-based rules and a trained model each judge the link. If both flag it, it goes to the top of the list.

## Model results

| Method | Phishing caught | Correct when it says phishing | Safe links flagged by mistake |
|---|---|---|---|
| Simple rule | 30.1% | 91.1% | 3.0% |
| Logistic Regression | 58.6% | 81.8% | 13.1% |
| XGBoost | 59.1% | 82.3% | 12.8% |

The test used 7,954 links from websites the model had never seen. The model is useful for ranking links, not for blocking them automatically.

## Project structure

```
├── scripts/
│   ├── urls_tools.py            # Clean a link and turn it into columns
│   ├── 01_clean.py             # Join, clean and sample the data
│   ├── 02_features.py          # Make the columns and the database
│   ├── 03_compare.sql          # The five SQL questions
│   ├── run_sql.py              # Run the SQL file
│   ├── 04_brands.py            # Search for copied brands
│   ├── 05_model.py             # Train and test the models
│   ├── 06_risk_level.py        # Points-based rules with reasons
│   ├── 07_both.py              # Join the rules and the model
│   └── 08_dashboard_files.py   # Make the small files for the dashboard
├── notebooks/
│   └── phishing_analysis.ipynb # Every question, chart and answer
├── app/
│   └── app.py                  # Streamlit dashboard
├── dashboard/                  # Small result files, no phishing links
├── models/                     # The trained model
├── tests/                      # Checks for the cleaning code
└── images/                     # Screenshots
```

## How to run it

**The dashboard and the notebook work without the raw data:**

```
pip install -r requirements.txt -r app/requirements.txt
streamlit run app/app.py
```

**The full project:** the raw data is not included, because it holds real phishing addresses. Download both files from the links above and save them as `data/raw/phishing_list.txt` and `data/raw/malicious_phish.csv`. Make an empty folder `data/clean`, then run:

```
python scripts/01_clean.py
python scripts/02_features.py
python scripts/run_sql.py
python scripts/04_brands.py
python scripts/05_model.py
python scripts/06_risk_level.py
python scripts/07_both.py
python scripts/08_dashboard_files.py
```

The phishing list is updated often, so a new download will give slightly different numbers.

**The tests:**

```
python -m unittest discover tests
```

## Limitations

- The test had equal numbers of phishing and safe links. Real traffic is mostly safe, so there would be more false alarms.
- An address alone can't prove that a link is safe. About 41% of phishing links were missed.
- The safe links are older than many of the phishing links.
- The phishing list seems to include some students' practice projects.
- The brand matches have not been checked by hand yet.

## Next steps

- Check 100 brand matches by hand and report how many are correct
- Collect newer safe links, so both groups are from the same time
- Build the same dashboard in Power BI

## Author

**Deepanshu Agarwal**

- GitHub: [YOUR-USERNAME](https://github.com/YOUR-USERNAME)
- LinkedIn: [YOUR-NAME](https://www.linkedin.com/in/YOUR-NAME)
