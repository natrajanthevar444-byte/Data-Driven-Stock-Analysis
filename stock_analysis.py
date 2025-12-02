# -------------------------------------------------------------
# 📌 STOCK ANALYSIS STREAMLIT DASHBOARD 
# -------------------------------------------------------------

import streamlit as st
import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt

# -------------------------------------------------------------
# 🔌 DATABASE LOADER
# -------------------------------------------------------------
def load_data():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Shadow@44",
        database="stock_analysis",
        auth_plugin="mysql_native_password"
    )

    df = pd.read_sql("SELECT * FROM stock_data", conn)
    sector_df = pd.read_sql("SELECT * FROM sector_info", conn)

    conn.close()

    df["Date"] = pd.to_datetime(df["Date"])
    df["Ticker"] = df["Ticker"].str.strip()
    sector_df["Ticker"] = sector_df["Ticker"].str.strip()

    # FIX: remove incorrect Sector column from stock_data
    df = df.drop(columns=["Sector"], errors="ignore")

    # Merge clean sector info
    df = df.merge(sector_df[["Ticker", "Sector"]], on="Ticker", how="left")

    return df

# -------------------------------------------------------------
# 📘 STREAMLIT PAGE SETTINGS
# -------------------------------------------------------------
st.set_page_config(page_title="Stock Analysis Dashboard", layout="wide")
st.title("📈 Stock Analysis Dashboard")
st.markdown("### Market-Wide Insights Based on MySQL Data")

# -------------------------------------------------------------
# 📥 LOAD DATA FROM DATABASE
# -------------------------------------------------------------
df = load_data()

st.write("### 📄 Entire Market Data")
st.dataframe(df)

# -------------------------------------------------------------
# ⚡ TOP 10 MOST VOLATILE STOCKS
# -------------------------------------------------------------
st.write("### ⚡ Top 10 Most Volatile Stocks")

vol_df = df.copy()
vol_df["Daily Return"] = vol_df.groupby("Ticker")["Close"].pct_change()

volatility = (
    vol_df.groupby("Ticker")["Daily Return"]
    .std()
    .sort_values(ascending=False)
)

top10_vol = volatility.head(10).reset_index()
st.bar_chart(top10_vol.set_index("Ticker"))


# -------------------------------------------------------------
# 🏆 CUMULATIVE RETURNS — TOP 5 STOCKS
# -------------------------------------------------------------
st.write("### 🏆 Top 5 Stocks by Cumulative Returns")

cum_df = df.copy()
cum_df["Daily Return"] = cum_df.groupby("Ticker")["Close"].pct_change()
cum_df["Cumulative Return"] = cum_df.groupby("Ticker")["Daily Return"].transform(
    lambda x: (1 + x).cumprod() - 1
)

final_returns = (
    cum_df.groupby("Ticker")["Cumulative Return"]
    .last()
    .sort_values(ascending=False)
)

top5 = final_returns.head(5).index
cum_top5 = cum_df[cum_df["Ticker"].isin(top5)].drop_duplicates(
    subset=["Date", "Ticker"]
)

pivot_cum = cum_top5.pivot(index="Date", columns="Ticker", values="Cumulative Return")
st.line_chart(pivot_cum)


# -------------------------------------------------------------
# 📊 PERFORMANCE FILTER — TOP GAINERS / LOSERS
# -------------------------------------------------------------
st.write("### 📊 Performance Ranking")

perf_choice = st.radio("Select Performance View", ["Top 5 Gainers", "Top 5 Losers"], index=0)

final_returns_sorted = final_returns.sort_values(ascending=False)

if perf_choice == "Top 5 Gainers":
    st.write("### 🟢 Top 5 Gainers")
    st.bar_chart(final_returns_sorted.head(5))

elif perf_choice == "Top 5 Losers":
    st.write("### 🔴 Top 5 Losers")
    st.bar_chart(final_returns_sorted.tail(5))

# -------------------------------------------------------------
# 🏭 SECTOR-WISE AVERAGE YEARLY RETURN
# -------------------------------------------------------------
st.write("### 🏭 Sector-wise Average Yearly Return")

sec_df = df.copy()
sec_df = sec_df.sort_values(["Ticker", "Date"])

# Calculate daily return
sec_df["Daily Return"] = sec_df.groupby("Ticker")["Close"].pct_change()

# Remove NaN
sec_df = sec_df.dropna(subset=["Daily Return"])

# Extract year
sec_df["Year"] = sec_df["Date"].dt.year

# Calculate yearly return per ticker per year
sec_df["Yearly Return"] = sec_df.groupby(["Ticker", "Year"])["Daily Return"].transform(
    lambda x: (1 + x).prod() - 1
)

# Keep one row per ticker per year
yearly_df = sec_df.drop_duplicates(subset=["Ticker", "Year"])

# Compute average yearly return per sector
sector_yearly_avg = yearly_df.groupby("Sector")["Yearly Return"].mean().sort_values(ascending=False)

st.bar_chart(sector_yearly_avg)

# -------------------------------------------------------------
# 🔗 CORRELATION HEATMAP
# -------------------------------------------------------------
st.write("### 🔗 Stock Closing Price Correlation Matrix")

df_corr = df.sort_values(["Ticker", "Date"]).drop_duplicates(subset=["Date", "Ticker"])
corr_df = df_corr.pivot(index="Date", columns="Ticker", values="Close")
corr_df = corr_df.dropna(axis=1, thresh=len(corr_df) * 0.5)   # remove columns with too many NaN

corr_matrix = corr_df.pct_change().corr()

# Heatmap
fig, ax = plt.subplots(figsize=(12, 8))
im = ax.imshow(corr_matrix, cmap="coolwarm")

ax.set_xticks(range(len(corr_matrix)))
ax.set_yticks(range(len(corr_matrix)))
ax.set_xticklabels(corr_matrix.columns, rotation=90)
ax.set_yticklabels(corr_matrix.columns)
plt.colorbar(im, ax=ax)
ax.set_title("Correlation Heatmap")

st.pyplot(fig)

# -------------------------------------------------------------
# 📅  MONTHLY TOP 5 GAINERS & LOSERS
# -------------------------------------------------------------
st.write("### 📅 Monthly Top 5 Gainers & Losers")

monthly_df = df.copy()

# Fix: Remove rows with missing or invalid dates
monthly_df = monthly_df.dropna(subset=["Date"])

monthly_df = monthly_df.sort_values(["Ticker", "Date"])
monthly_df["Month"] = monthly_df["Date"].dt.to_period("M")

monthly_df["Daily Return"] = monthly_df.groupby("Ticker")["Close"].pct_change()

monthly_df["Monthly Return"] = monthly_df.groupby(["Ticker", "Month"])["Daily Return"].transform(
    lambda x: (1 + x).prod() - 1
)

monthly_final = monthly_df.drop_duplicates(subset=["Ticker", "Month"])
monthly_final["Month"] = monthly_final["Month"].astype(str)

months = sorted(monthly_final["Month"].unique())

# Organised layout - one expander per month
for month in months:
    with st.expander(f"📆 {month} — Monthly Top Gainers & Losers"):

        sub = monthly_final[monthly_final["Month"] == month]

        gainers = sub.sort_values("Monthly Return", ascending=False).head(5)
        losers = sub.sort_values("Monthly Return", ascending=True).head(5)

        col1, col2 = st.columns(2)

        # ---------------------
        # LEFT → TOP 5 GAINERS
        # ---------------------
        with col1:
            st.markdown("#### 🟢 Top 5 Gainers")
            if not gainers.empty:
                st.bar_chart(gainers.set_index("Ticker")["Monthly Return"])
            else:
                st.info("No data available for this month.")

        # ---------------------
        # RIGHT → TOP 5 LOSERS
        # ---------------------
        with col2:
            st.markdown("#### 🔴 Top 5 Losers")
            if not losers.empty:
                st.bar_chart(losers.set_index("Ticker")["Monthly Return"])
            else:
                st.info("No data available for this month.")