import streamlit as st
import requests
import pandas as pd

DEFAULT_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJjYThiY2NjMy00NTdhLTRjMjktYjYyYy02NDMyYWQ3OGRjZTUiLCJleHAiOjE3NTU4NjQ4NDAsImlhdCI6MTc1MzI3Mjg0MCwiaXNzIjoiaW52ZXN0ZGVmeS5jb20ifQ.8jyYpidD6kdTvWR8fcPh4boBjFQPo3wh4UVoKMkQ0w4"

if "api_key" not in st.session_state:
    st.session_state.api_key = DEFAULT_API_KEY

st.set_page_config(page_title="Macro Vol Dashboard", layout="wide")

st.sidebar.title("Navigation")
tabs = ["Vol Monitor", "Macro Themes", "Playbook", "Portfolio", "Backtest", "Settings", "Diagnostics"]
choice = st.sidebar.radio("Go to:", tabs)

def fetch_iv(asset, tenor, delta):
    key = st.session_state.api_key
    urls_to_try = [
        f"https://api.investdefy.com/volatility?symbol={asset}-USD&tenor={tenor}&delta={delta}",
        f"https://api.investdefy.com/volatility?symbol={asset}USD&tenor={tenor}&delta={delta}",
        f"https://api.investdefy.com/volatility?symbol={asset}&tenor={tenor}&delta={delta}",
    ]
    diag = []
    for url in urls_to_try:
        try:
            r = requests.get(url, headers={"Authorization": f"Bearer {key}"}, timeout=10)
            diag.append((url, r.status_code, r.text[:200]))
            if r.status_code == 200:
                data = r.json()
                if isinstance(data, dict):
                    iv = data.get("iv") or data.get("data", {}).get("iv")
                    if iv:
                        return iv, diag
        except Exception as e:
            diag.append((url, "EXCEPTION", str(e)))
    return None, diag

if choice == "Vol Monitor":
    st.header("Vol Monitor (49Δ, 7d/30d)")
    assets = ["BTC", "ETH"]
    tenors = ["7d", "30d"]
    delta = "49"
    table = []
    for asset in assets:
        row = {"Asset": asset}
        for t in tenors:
            iv, diag = fetch_iv(asset, t, delta)
            row[f"{t} IV"] = iv if iv else "error"
            st.session_state.setdefault("diag", {}).setdefault(asset, {})[t] = diag
        table.append(row)
    st.table(pd.DataFrame(table))
    st.info("Check Diagnostics tab for API call details.")

elif choice == "Macro Themes":
    st.header("Macro Themes")
    df = pd.DataFrame({
        "Theme": ["Inflation", "Rates", "Crypto", "Geopolitics"],
        "Weight": [0.4, 0.3, 0.2, 0.1]
    })
    st.bar_chart(df.set_index("Theme"))

elif choice == "Playbook":
    st.header("Playbook Generator")
    st.json({
        "Inflation Up": {"Equities": "Short", "Bonds": "Short", "Commodities": "Long"},
        "Rates Down": {"Equities": "Long", "Bonds": "Long", "USD": "Short"},
    })

elif choice == "Portfolio":
    st.header("Portfolio Tracker (Demo)")
    if "nav" not in st.session_state:
        st.session_state.nav = 100
    add = st.number_input("Add PnL", value=0.0)
    if st.button("Update NAV"):
        st.session_state.nav += add
    st.metric("Current NAV", st.session_state.nav)

elif choice == "Backtest":
    st.header("Backtest (Toy)")
    st.line_chart(pd.Series([100, 102, 101, 105, 107], name="NAV"))

elif choice == "Settings":
    st.header("Settings")
    new_key = st.text_input("API Key", value=st.session_state.api_key, type="password")
    if st.button("Save Key"):
        st.session_state.api_key = new_key
        st.success("API key saved for this session")

elif choice == "Diagnostics":
    st.header("Diagnostics")
    if "diag" in st.session_state:
        for asset, tdict in st.session_state.diag.items():
            st.subheader(asset)
            for tenor, entries in tdict.items():
                st.text(f"{tenor}:")
                for url, status, text in entries:
                    st.text(f"  {url} -> {status} | {text}")
    else:
        st.write("No diagnostics available yet. Run Vol Monitor first.")
