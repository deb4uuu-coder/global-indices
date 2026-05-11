import streamlit as st
import yfinance as yf
import pandas as pd

# =========================================================
# PAGE SETTINGS
# =========================================================
st.set_page_config(
    page_title="Global Index Dashboard",
    layout="wide"
)

st.title("🌍 Global Market Dashboard")

# =========================================================
# INDEX LIST
# =========================================================
indices = {

    # INDIA
    "NIFTY 50": "^NSEI",
    "BANK NIFTY": "^NSEBANK",
    "SENSEX": "^BSESN",
    "FINNIFTY": "^CNXFINSERVICE",
    "NIFTY IT": "^CNXIT",

    # USA
    "S&P 500": "^GSPC",
    "NASDAQ": "^IXIC",
    "DOW JONES": "^DJI",
    "RUSSELL 2000": "^RUT",
    "VIX": "^VIX"
}

# =========================================================
# STORAGE VARIABLES
# =========================================================
all_data = []
chart_df = pd.DataFrame()

# =========================================================
# FETCH DATA
# =========================================================
for name, ticker in indices.items():

    try:

        # Download data
        df = yf.download(
            ticker,
            period="5y",
            auto_adjust=True,
            progress=False
        )

        # Skip if empty
        if df.empty:
            continue

        # Fix MultiIndex issue
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        # Current and previous close
        curr = float(df["Close"].iloc[-1])
        prev = float(df["Close"].iloc[-2])

        # =====================================================
        # ATH CALCULATION
        # =====================================================
        ath = float(df["Close"].max())

        from_ath = ((curr - ath) / ath) * 100

        # =====================================================
        # DMA CALCULATIONS
        # =====================================================
        dma20 = df["Close"].rolling(20).mean().iloc[-1]
        dma50 = df["Close"].rolling(50).mean().iloc[-1]
        dma100 = df["Close"].rolling(100).mean().iloc[-1]
        dma200 = df["Close"].rolling(200).mean().iloc[-1]

        # =====================================================
        # RETURNS
        # =====================================================
        try:
            ret_3d = ((curr - df["Close"].iloc[-4]) /
                      df["Close"].iloc[-4]) * 100
        except:
            ret_3d = None

        try:
            ret_week = ((curr - df["Close"].iloc[-6]) /
                        df["Close"].iloc[-6]) * 100
        except:
            ret_week = None

        try:
            ret_month = ((curr - df["Close"].iloc[-22]) /
                         df["Close"].iloc[-22]) * 100
        except:
            ret_month = None

        # =====================================================
        # STORE DATA
        # =====================================================
        result = {
            "Index": name,
            "Price": round(curr, 2),
            "Today %": round(((curr - prev) / prev) * 100, 2),
            "ATH": round(ath, 2),
            "From ATH %": round(from_ath, 2),

            "20 DMA %": round(((curr - dma20) / dma20) * 100, 2),
            "50 DMA %": round(((curr - dma50) / dma50) * 100, 2),
            "100 DMA %": round(((curr - dma100) / dma100) * 100, 2),
            "200 DMA %": round(((curr - dma200) / dma200) * 100, 2),

            "Last 3D %": round(ret_3d, 2) if ret_3d else None,
            "Last Week %": round(ret_week, 2) if ret_week else None,
            "Last Month %": round(ret_month, 2) if ret_month else None
        }

        all_data.append(result)

        # =====================================================
        # CHART DATA
        # =====================================================
        hist_6m = df["Close"].tail(126)

        if not hist_6m.empty:

            normalized = (
                hist_6m / hist_6m.iloc[0]
            ) * 100

            chart_df[name] = normalized.values

    except Exception as e:
        st.error(f"Error loading {name}: {e}")

# =========================================================
# DATAFRAME
# =========================================================
if len(all_data) > 0:

    result_df = pd.DataFrame(all_data)

    result_df = result_df.sort_values(
        by="Today %",
        ascending=False
    )

    st.subheader("📊 Market Performance")

    st.dataframe(
        result_df,
        use_container_width=True,
        height=650
    )

# =========================================================
# CHART
# =========================================================
if not chart_df.empty:

    st.subheader("📈 6-Month Relative Performance")

    st.line_chart(chart_df)

# =========================================================
# METRICS
# =========================================================
st.subheader("🔥 Quick Snapshot")

col1, col2, col3 = st.columns(3)

try:

    nifty = next(
        x for x in all_data if x["Index"] == "NIFTY 50"
    )

    spx = next(
        x for x in all_data if x["Index"] == "S&P 500"
    )

    nasdaq = next(
        x for x in all_data if x["Index"] == "NASDAQ"
    )

    with col1:
        st.metric(
            "NIFTY 50",
            nifty["Price"],
            f'{nifty["Today %"]}%'
        )

    with col2:
        st.metric(
            "S&P 500",
            spx["Price"],
            f'{spx["Today %"]}%'
        )

    with col3:
        st.metric(
            "NASDAQ",
            nasdaq["Price"],
            f'{nasdaq["Today %"]}%'
        )

except:
    pass

# =========================================================
# FOOTER
# =========================================================
st.caption("Data Source: Yahoo Finance")