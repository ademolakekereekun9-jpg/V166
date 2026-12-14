import streamlit as st
import yfinance as yf
import pandas as pd
import requests
from datetime import datetime

st.set_page_config(page_title="V166", layout="wide")
st.title("V166 - MT5 Control Panel")

COEF = 2.2
MAX_STEPS = 3
DEALS_PER_TRADE = 5
PAYOUT = 0.92
OWNER_PCT = 0.10
BLOCK_LIMIT = 50
RENEW_FEE = 20
EXPIRY = "2027-01-10"
MIMIPAY = "9130644487"
EXNESS_LINK = "https://one.exnessonelink.com/a/6b0g9f1s1c"
PAIRS = ["XAUUSD", "EURUSD", "GBPUSD", "USDJPY", "BTCUSD", "XAUUSDm"]
STAKES = [1,5,10,20,50,100,200,500,1000]

# --- FIX: remember scan + approval so app doesn't restart ---
if "results" not in st.session_state:
    st.session_state.results = None
if "pick" not in st.session_state:
    st.session_state.pick = None
if "approved" not in st.session_state:
    st.session_state.approved = False

st.sidebar.header("Client Setup")
mt5_login = st.sidebar.text_input("MT5 Login")
mt5_server = st.sidebar.text_input("MT5 Server", "Exness-MT5Real")
balance = st.sidebar.number_input("Balance (USC) - $1 = 1 USC", value=1000.0)
max_safe = balance / 8.04
st.sidebar.info(f"Max Safe Stake: ${max_safe:.2f} (Balance / 8.04)")
st.sidebar.markdown(f"[OPEN BROKER - Exness]({EXNESS_LINK})")
bot_token = st.sidebar.text_input("Telegram Bot Token", type="password")
chat_id = st.sidebar.text_input("Telegram Chat ID")

st.subheader("1. Pick Stake")
stake = st.radio("Stake", STAKES + ["CUSTOM"], horizontal=True)
if stake == "CUSTOM":
    stake = st.number_input("Custom Stake $", value=20.0)
if stake > max_safe:
    st.error(f"⛔ Stake ${stake} > Max Safe ${max_safe:.2f} - Pick lower stake")
    st.stop()

st.subheader("2. Owner / Renewal")
owed = st.number_input("Owner Owed (10%) $", value=0.0)
if owed > BLOCK_LIMIT:
    st.error(f"⛔ BLOCKED - You owe Owner ${owed:.2f}\nPay to Mimi Pay: {MIMIPAY}\nSend receipt to Owner to unblock")
    st.stop()
else:
    st.success(f"Active - Expiry: {EXPIRY} | Renew: ${RENEW_FEE} / 30 days | Mimi Pay: {MIMIPAY}")
    st.caption("MoMo: 9130644487 | MiniPay: 9130644487")

st.subheader("3. Safety")
lost_today = st.number_input("Lost Deals Today", value=0, min_value=0, max_value=5)
if lost_today >= 2:
    st.error("🛑 Daily Stop - 2 lost Deals reached. Bot stopped for today.")
    st.stop()
st.info("Trading Hours: 9am - 6pm Lagos | Daily Stop after 2 lost Deals")

def signal_for(symbol):
    mapping = {"XAUUSD":"GC=F","EURUSD":"EURUSD=X","GBPUSD":"GBPUSD=X","USDJPY":"USDJPY=X","BTCUSD":"BTC-USD","XAUUSDm":"GC=F"}
    ysym = mapping.get(symbol, "EURUSD=X")
    df = yf.download(ysym, period="5d", interval="15m", progress=False)
    if df.empty:
        return None
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    close = df['Close']
    ema9 = close.ewm(span=9).mean()
    ema21 = close.ewm(span=21).mean()
    macd = close.ewm(span=12).mean() - close.ewm(span=26).mean()
    sig = close.ewm(span=9).mean() - macd
    last_ema9, last_ema21 = float(ema9.iloc[-1]), float(ema21.iloc[-1])
    last_macd, last_sig = float(macd.iloc[-1]), float(sig.iloc[-1])
    if last_ema9 > last_ema21 and last_macd > last_sig:
        s = "BUY 🟢"
    elif last_ema9 < last_ema21 and last_macd < last_sig:
        s = "SELL 🔴"
    else:
        s = "HOLD 🟡"
    return s, float(close.iloc[-1]), df

if st.button("🔍 SCAN - AUTO PAIR (EMA9/21 + MACD M15)", use_container_width=True):
    results = []
    for p in PAIRS:
        out = signal_for(p)
        if out:
            s, price, df = out
            results.append({"Pair": p, "Price": round(price, 2), "Signal": s, "Data": df})
    if results:
        st.session_state.results = results
        st.session_state.pick = next((r for r in results if "HOLD" not in r["Signal"]), results[0])
        st.session_state.approved = False
    else:
        st.error("No data - check internet")

# --- Show saved scan even after restart ---
if st.session_state.results:
    results = st.session_state.results
    pick = st.session_state.pick
    st.dataframe(pd.DataFrame([{k:v for k,v in r.items() if k!="Data"} for r in results]), use_container_width=True)
    st.subheader(f"AUTO PAIR: {pick['Pair']} - {pick['Signal']}")
    st.line_chart(pick["Data"]['Close'])
    st.subheader(f"Deal Plan - Stake ${stake} | Coef {COEF} | Steps {MAX_STEPS} | Deals {DEALS_PER_TRADE}")
    steps = []
    cur = float(stake)
    for i in range(1, MAX_STEPS+1):
        win = cur * PAYOUT
        steps.append({"Step": i, "Stake": round(cur,2), "Win +92%": round(win,2), "Loss": round(-cur,2)})
        cur *= COEF
    st.table(pd.DataFrame(steps))
    total_profit = float(stake) * PAYOUT * DEALS_PER_TRADE
    owner_cut = total_profit * OWNER_PCT
    st.success(f"If 5/5 Deals Win: Total +${total_profit:.2f} | You Keep ${total_profit-owner_cut:.2f} (90%) | Owner ${owner_cut:.2f} (10%)")
    st.subheader("Owner Approval - Option A")
    st.info(f"Client picked: Stake ${stake} on {pick['Pair']} | MT5: {mt5_login} / {mt5_server} - Waiting for Owner to Approve / Override / Stop")

    if st.session_state.approved:
        st.success("Approved - Bot STARTED ✅")
    else:
        if st.button("✅ OWNER APPROVE & START"):
            st.session_state.approved = True
            st.success("Approved - Bot would START on MT5 (via V166.py Telegram bot)")
            if bot_token and chat_id:
                msg = f"V166 START\nPair: {pick['Pair']} {pick['Signal']}\nStake: ${stake}\nSteps: {MAX_STEPS} Coef: {COEF}\nDeals: {DEALS_PER_TRADE}\nMT5: {mt5_login}"
                try:
                    r = requests.post(f"https://api.telegram.org/bot{bot_token}/sendMessage", data={"chat_id": chat_id, "text": msg})
                    if r.json().get("ok"):
                        st.success("Sent to Telegram!")
                    else:
                        st.error(f"Telegram failed: {r.text}")
                except Exception as e:
                    st.error(f"Telegram error: {e}")
            else:
                st.warning("Fill Bot Token + Chat ID in sidebar to send Telegram")
            st.rerun()

st.caption("V166 MT5 | Top Po Movement Style: Deal 1 Step 1, waiting for signal, trade in progress, Done: 5/5 | $1 = 1 USC | 5 Micro Orders per Deal")
