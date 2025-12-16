import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="GemsCap Quant App", layout="wide")

st.title("GemsCap Quant Developer Assignment")
st.subheader("Live Crypto Price Analysis")

# Load data
df = pd.read_json("data/ticks.ndjson", lines=True)

# Convert timestamp
df["ts"] = pd.to_datetime(df["ts"])

# Select symbol
symbol = st.selectbox("Select Symbol", df["symbol"].unique())

# Filter & resample
df_symbol = df[df["symbol"] == symbol][["ts", "price"]].copy()
df_symbol.set_index("ts", inplace=True)

df_symbol = df_symbol.resample("1S")["price"].mean().dropna().reset_index()

# Simulated bid-ask spread
df_symbol["bid"] = df_symbol["price"] * (1 - 0.0002)
df_symbol["ask"] = df_symbol["price"] * (1 + 0.0002)
df_symbol["spread"] = df_symbol["ask"] - df_symbol["bid"]

# Z-score calculation
window = 20
df_symbol["mean_price"] = df_symbol["price"].rolling(window).mean()
df_symbol["std_price"] = df_symbol["price"].rolling(window).std()
df_symbol["z_score"] = (
    (df_symbol["price"] - df_symbol["mean_price"]) / df_symbol["std_price"]
)

# Price chart
fig = px.line(
    df_symbol,
    x="ts",
    y="price",
    title=f"Price Trend for {symbol.upper()}"
)

# Spread chart
fig2 = px.line(
    df_symbol,
    x="ts",
    y="spread",
    title=f"Bid-Ask Spread for {symbol.upper()}"
)

# Z-score chart
fig3 = px.line(
    df_symbol,
    x="ts",
    y="z_score",
    title=f"Z-Score (Mean Reversion Indicator) for {symbol.upper()}"
)

# Display charts
st.plotly_chart(fig, use_container_width=True)
st.plotly_chart(fig2, use_container_width=True)
st.plotly_chart(fig3, use_container_width=True)

# Trading signal
st.subheader("Trading Signal")
latest_z = df_symbol["z_score"].iloc[-1]

if latest_z > 1:
    st.error("SELL SIGNAL: Price above mean")
elif latest_z < -1:
    st.success("BUY SIGNAL: Price below mean")
else:
    st.info("HOLD: Price near mean")

st.write("Total ticks:", len(df_symbol))
