from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

DATA = Path(__file__).parent.parent / "dashboard"
BLUE, GREY = "#257de0", "#b3b3b3"

st.set_page_config(page_title="Phishing URL Analysis", layout="wide")


def load(name):
    return pd.read_csv(DATA / f"{name}.csv")


def show(fig, height, suffix=""):
    """The same clean look for every chart."""
    fig.update_traces(texttemplate="%{x:,}" + suffix, textposition="outside", cliponaxis=False,
                      hovertemplate="%{y}: %{x:,}" + suffix + "<extra></extra>")
    fig.update_layout(height=height, margin=dict(l=0, r=60, t=10, b=0), bargap=0.35,
                      legend=dict(orientation="h", y=1.08, x=0, traceorder="normal"))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(autorange="reversed", title=None)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def bars(names, values, highlight_first=True):
    """One set of bars. The first bar is blue, because the title is about it."""
    colors = [BLUE if i == 0 and highlight_first else GREY for i in range(len(names))]
    return go.Figure(go.Bar(x=values, y=names, orientation="h", marker_color=colors))


st.title("Phishing URL Analysis")
st.write("How phishing links differ from safe links, and what a security team should check first.")
page1, page2, page3 = st.tabs(["Safe vs phishing", "Brands and hosting", "What to do"])

# ---------- PAGE 1 ----------
with page1:
    signs = load("signs")
    phishing = signs[signs["label"] == "phishing"].sort_values("percent", ascending=False)
    safe = signs[signs["label"] == "safe"].set_index("sign").loc[phishing["sign"]].reset_index()
    top_phishing, top_safe = phishing["percent"].iloc[0], safe["percent"].iloc[0]

    a, b, c = st.columns(3)
    a.metric("Links after cleaning", "1,106,310")
    b.metric("Links compared", "40,000", help="20,000 phishing and 20,000 safe")
    c.metric("Login words, phishing vs safe", f"{top_phishing / top_safe:.0f}x more")

    st.subheader(f"Login words appear in {top_phishing}% of phishing links and {top_safe}% of safe links")
    fig = go.Figure([
        go.Bar(name="Phishing", x=phishing["percent"], y=phishing["sign"], orientation="h", marker_color=BLUE),
        go.Bar(name="Safe", x=safe["percent"], y=safe["sign"], orientation="h", marker_color=GREY),
    ])
    show(fig, 380, "%")

    ends = load("endings").sort_values("phishing", ascending=False)
    st.subheader(f"Five free domain endings: {ends['phishing'].sum()} phishing links, {ends['safe'].sum()} safe links")
    show(bars(ends["tld"], ends["phishing"], highlight_first=False), 230)
    st.caption("A warning sign, not proof. The safe links are older than many of the phishing links.")

# ---------- PAGE 2 ----------
with page2:
    brands = load("brands")
    how_many = st.slider("How many brands to show", 5, len(brands), 10)
    top = brands.sort_values("websites", ascending=False).head(how_many)
    st.subheader(f"{top['brand'].iloc[0]} is copied on {top['websites'].iloc[0]:,} websites, "
                 f"the most of {len(brands)} brands searched")
    show(bars(top["brand"], top["websites"]), 60 + 32 * how_many)
    st.caption("Found by searching for brand names in phishing links. A hand check of 100 matches is still to be done.")

    host = load("hosting").groupby("company", as_index=False)["websites"].sum()
    host = host.sort_values("websites", ascending=False).head(8)
    st.subheader("Three services host about the same number of phishing websites")
    show(bars(host["company"], host["websites"], highlight_first=False), 320)
    st.caption("Counted from the 15 most used hosting domains. These companies are not the attackers.")

# ---------- PAGE 3 ----------
with page3:
    priority = load("priority")
    st.subheader(f"When the rules and the model agree, {priority['phishing_pct'].iloc[0]}% of links are phishing")
    show(bars(priority["priority"], priority["phishing_pct"]), 210, "%")
    st.caption("Tested on 7,954 links the model had never seen, half of them phishing. "
               "In real life most links are safe, so there would be more false alarms.")

    left, right = st.columns(2)
    with left:
        st.subheader("Fake pages copied on many websites")
        pages = load("pages").sort_values("main_domains", ascending=False).rename(columns={"page_name": "Page", "websites": "Websites",
                                              "main_domains": "Main domains"})
        st.dataframe(pages, hide_index=True, width="stretch")
    with right:
        st.subheader("Recommendations")
        st.markdown(
            "1. **Check first** the links that both the rules and the model flag.\n"
            "2. **Look closer** at links on free hosting services, above all with a login word.\n"
            "3. **Block repeated page names** such as `/login_to_facebook.html`, "
            "after checking that no real page uses them.\n"
        )
        st.info("The address alone can't prove that a link is safe. A person should make the final decision.")
