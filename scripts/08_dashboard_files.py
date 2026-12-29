import os
import pandas as pd

IN, OUT = "data/clean/", "dashboard/"
os.makedirs(OUT, exist_ok=True)

# Page 1: warning signs. Turn wide columns into rows, because Tableau likes long tables
names = {"keyword_pct": "Login or bank word", "long_code_pct": "Very long random code",
         "fake_brand_pct": "Fake brand name", "sensitive_pct": "Field like email or token",
         "ip_pct": "IP address as the name"}
signs = pd.read_csv(IN + "dashboard_q1.csv").rename(columns=names)
signs = signs.melt(id_vars="label", value_vars=list(names.values()), var_name="sign", value_name="percent")
signs.to_csv(OUT + "signs.csv", index=False)

# Page 1: the five endings that were free for years
ends = pd.read_csv(IN + "dashboard_q5.csv")
ends = ends[ends["tld"].isin(["tk", "ml", "ga", "cf", "gq"])][["tld", "phishing", "safe"]]
ends["tld"] = "." + ends["tld"]
ends.to_csv(OUT + "endings.csv", index=False)

# Page 2: hosting services, grouped by company
company = {"pages.dev": "Cloudflare", "r2.dev": "Cloudflare", "workers.dev": "Cloudflare",
           "appspot.com": "Google", "web.app": "Google", "duckdns.org": "Duck DNS",
           "weebly.com": "Weebly", "weeblysite.com": "Weebly", "000webhostapp.com": "000webhost"}
host = pd.read_csv(IN + "dashboard_q3.csv")
host["company"] = host["domain"].map(company).fillna(host["domain"])
host[["company", "domain", "websites", "urls"]].to_csv(OUT + "hosting.csv", index=False)

# Page 2: brands
pd.read_csv(IN + "dashboard_brands.csv").to_csv(OUT + "brands.csv", index=False)

# Page 3: repeated pages. Leave out normal page names and student projects
normal = ["/login.php", "/index.html", "/login", "/login.html", "/index.php", "/us", "/pc",
          "/profile.html", "/connect.html", "/netflix-clone", "/instagram-me"]
pages = pd.read_csv(IN + "dashboard_q4.csv")
pages[~pages["page_name"].isin(normal)].to_csv(OUT + "pages.csv", index=False)

# Page 3: model and priority
pd.read_csv(IN + "dashboard_model.csv").to_csv(OUT + "model.csv", index=False)
pd.read_csv(IN + "dashboard_priority.csv").to_csv(OUT + "priority.csv", index=False)

for name in sorted(os.listdir(OUT)):
    print(name, pd.read_csv(OUT + name).shape)