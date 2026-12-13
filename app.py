import streamlit as st
import yfinance as yf
import pandas as pd

st.set_page_config(page_title="V166", layout="wide")
st.title("V166 - Stock Scanner")

ticker = st.text_input("Ticker", "AAPL").upper()
if st.button("Scan"):
    df = yf.download(ticker, period="6mo", progress=False)
    if df.empty:
        st.error("No data found")
    else:
        st.line_chart(df['Close'])
        st.dataframe(df.tail(10))
