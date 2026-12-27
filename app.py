import pandas as pd
import streamlit as st

st.set_page_config(page_title="Zippto Night Owl", layout="wide")

@st.cache_data  # data ek hi baar load hoga
def load():
    d = pd.read_csv("app_data/orders_clean.csv.gz", parse_dates=["ts"])
    d["week"] = d["ts"].dt.to_period("W").dt.start_time.dt.strftime("%Y-%m-%d")
    d["night"] = d["ts"].dt.hour < 4
    d["band"] = pd.cut(d["ts"].dt.hour, [-1, 3, 11, 17, 23],
                       labels=["00-04", "06-12", "12-18", "18-24"]).astype(str)
    d["on_time"] = d["delivered_minutes"] <= d["promised_minutes"]
    return d

orders = load()
# har city ki ek hafte ki night store cost (total 8 hafte ka hai)
week_cost = pd.read_csv("app_data/store_cost.csv").set_index("city")["cost"] / 8
# har city-week mein total night orders
all_night = orders[orders["night"]].groupby(["city", "week"]).size()

st.title("Zippto Night Owl")
f = orders
for col in ["city", "band", "week", "experiment_group"]:
    picked = st.sidebar.multiselect(col, sorted(orders[col].dropna().unique()))
    if picked:  # kuch chuna ho tabhi filter lagao
        f = f[f[col].isin(picked)]
if f.empty:
    st.warning("No orders for this filter")
    st.stop()

def kpis(d):
    night = d[d["night"]]
    cost = 0
    if len(night):
        chosen = night.groupby(["city", "week"]).size()
        # store cost utni, jitna hissa orders ka chuna gaya hai
        share = chosen / all_night.loc[chosen.index]
        cost = (share * week_cost.loc[chosen.index.get_level_values("city")].values).sum()
    per_customer = d.groupby("customer_id").size()
    return {"Orders": len(d),
            "GMV (lakh)": round(d["gmv"].sum() / 1e5, 1),
            "AOV": round(d["gmv"].mean(), 1),
            "Margin/order": round((d["cm"].sum() - cost) / len(d), 2),
            "Repeat %": round(100 * (per_customer >= 2).mean(), 2),
            "On-time %": round(100 * d["on_time"].mean(), 2)}

t1, t2, t3, t4, t5, t6 = st.tabs(["Dashboard", "Data quality & margin", "12 answers", "Experiment", "CFO memo & AI", "Bonus"])

with t1:
    for box, (name, value) in zip(st.columns(6), kpis(f).items()):
        box.metric(name, f"{value:,}")
    st.subheader("Weekly trend")
    weekly = pd.DataFrame({w: kpis(d) for w, d in f.groupby("week")}).T
    metric = st.selectbox("Metric", weekly.columns)
    st.line_chart(weekly[metric])
    st.subheader("Drill-down")
    level = st.selectbox("Group by", ["city", "store_id", "band", "experiment_group"])
    st.dataframe(pd.DataFrame({k: kpis(d) for k, d in f.groupby(level)}).T)
    value = st.selectbox("Show orders for", sorted(f[level].dropna().unique()))
    st.dataframe(f[f[level] == value].head(500))

with t2:
    st.subheader("Data quality")
    st.dataframe(pd.read_csv("app_data/quality.csv"))
    st.subheader("Margin per order (since launch)")
    st.dataframe(pd.read_csv("app_data/margin.csv"))
    st.write("Night orders are not margin-positive. With refunds deducted, night margin is -34.44.")

with t3:
    st.markdown(open("app_data/ANSWERS.md").read())

with t4:
    for title, file in [("Randomisation (pre-launch)", "balance"),
                        ("Effects", "effects"), ("Novelty by week", "weekly")]:
        st.subheader(title)
        st.dataframe(pd.read_csv(f"app_data/{file}.csv"))
    st.write("Size p=0.34, city p=0.49. Night orders rose, but margin fell and the lift reached 0% by week 8.")

with t5:
    st.markdown(open("MEMO.md").read())
    st.markdown(open("AI_JUDGEMENT.md").read())

with t6:
    st.subheader("Do night users order more in the day?")
    st.dataframe(pd.read_csv("app_data/day_orders.csv"))
    st.write("DiD -0.053, 95% CI -0.114 to 0.008, p=0.09: no clear difference. Not a randomised comparison.")

    st.subheader("4-week night order forecast")
    st.dataframe(pd.read_csv("app_data/forecast.csv"))
    st.write("Last-4-week average. Backtest MAPE 2.2% (trend line: 3.6%). The range is approximate.")

    st.subheader("Ask the data (since launch)")
    q = st.text_input("Example: margin night hyderabad").lower()
    if q:
        words = q.replace("?", " ").split()  # sawaal ko shabdon mein todo
        names = {"margin": "Margin/order", "aov": "AOV", "gmv": "GMV (lakh)",
                 "repeat": "Repeat %", "time": "On-time %", "order": "Orders"}
        # pehla keyword jo sawaal mein mile
        metric = next((v for k, v in names.items() if k in q), None)
        d = orders[orders["ts"] >= "2026-09-28"]
        cities = [c for c in d["city"].unique() if c.lower() in q]
        if cities:
            d = d[d["city"].isin(cities)]
        if "night" in words or "raat" in words:
            d = d[d["night"]]
        elif "day" in words or "din" in words:
            d = d[~d["night"]]
        for group in ["control", "free"]:
            if group in q:
                d = d[d["experiment_group"].str.startswith(group, na=False)]
        if metric is None or d.empty:
            st.info("Try: orders, gmv, aov, margin, repeat or on time, with a city and night/day.")
        else:
            st.metric(metric, f"{kpis(d)[metric]:,}")
