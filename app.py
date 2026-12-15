import streamlit as st
import yfinance as yf
import pandas as pd
import requests
from datetime import datetime, timedelta

st.set_page_config(page_title="V166 Admin", layout="wide")

# --- KEEP ALIVE - Stops sleeping ---
# UptimeRobot pings: https://your-app.streamlit.app/?health=1
query = st.query_params
if query.get("health") == "1":
    st.write("OK - V166 Alive")
    st.stop()

st.title("V166 - My Gold Radar")

# --- YOUR LINKS ---
COEF = 2.2
MAX_STEPS = 3
DEALS_PER_TRADE = 5
PAYOUT = 0.92
OWNER_PCT = 0.10
BLOCK_LIMIT = 50
RENEW_FEE = 20
MIMIPAY = "9130644487"
EXNESS_LINK = "https://one.exnessonelink.com/a/6hsdtwnl5j"
TELEGRAM_GROUP = "https://t.me/naC66hU4ZjVk"
PAIRS = ["XAUUSD", "EURUSD", "GBPUSD", "USDJPY", "BTCUSD", "XAUUSDm"]
PAIR_MAP = {"XAUUSD":"GC=F","EURUSD":"EURUSD=X","GBPUSD":"GBPUSD=X","USDJPY":"USDJPY=X","BTCUSD":"BTC-USD","XAUUSDm":"GC=F"}

# --- STATE ---
if "bot_running" not in st.session_state:
    st.session_state.bot_running = False
if "signal" not in st.session_state:
    st.session_state.signal = "Not scanned yet"
if "price" not in st.session_state:
    st.session_state.price = 0
if "pair" not in st.session_state:
    st.session_state.pair = "XAUUSD"
if "last_scan" not in st.session_state:
    st.session_state.last_scan = ""
if "stake" not in st.session_state:
    st.session_state.stake = 20
if "show_admin" not in st.session_state:
    st.session_state.show_admin = False
if "show_join" not in st.session_state:
    st.session_state.show_join = False
if "show_sub" not in st.session_state:
    st.session_state.show_sub = False
if "show_10pct" not in st.session_state:
    st.session_state.show_10pct = False
if "history" not in st.session_state:
    st.session_state.history = []
if "subscribed" not in st.session_state:
    st.session_state.subscribed = False
if "expiry" not in st.session_state:
    st.session_state.expiry = "2027-01-10"
if "owed" not in st.session_state:
    st.session_state.owed = 0.0
if "total_profit" not in st.session_state:
    st.session_state.total_profit = 0.0
if "scan_results" not in st.session_state:
    st.session_state.scan_results = []
if "scan_df" not in st.session_state:
    st.session_state.scan_df = None

# --- SIDEBAR ---
st.sidebar.header("Client Setup")
mt5_login = st.sidebar.text_input("MT5 Login")
mt5_server = st.sidebar.text_input("MT5 Server", "Exness-MT5Real")
balance = st.sidebar.number_input("Balance (USC) - $1 = 1 USC", value=1000.0)
bot_token = st.sidebar.text_input("Telegram Bot Token", type="password")
chat_id = st.sidebar.text_input("Telegram Chat ID")
max_safe = balance / 8.04
st.sidebar.info(f"Balance: ${balance} | Max Safe: ${max_safe:.2f} (Balance / 8.04)")
st.sidebar.markdown(f"[🚀 OPEN BROKER - Exness]({EXNESS_LINK})")
st.sidebar.markdown(f"[👥 JOIN TELEGRAM GROUP]({TELEGRAM_GROUP})")
st.sidebar.caption(f"MoMo: {MIMIPAY} | MiniPay: {MIMIPAY}")
st.sidebar.success("🟢 Keep-Alive: ON - UptimeRobot pings every 5 mins")

def signal_for(symbol):
    ysym = PAIR_MAP.get(symbol, "EURUSD=X")
    try:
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
        if float(ema9.iloc[-1]) > float(ema21.iloc[-1]) and float(macd.iloc[-1]) > float(sig.iloc[-1]):
            s = "BUY 🟢"
        elif float(ema9.iloc[-1]) < float(ema21.iloc[-1]) and float(macd.iloc[-1]) < float(sig.iloc[-1]):
            s = "SELL 🔴"
        else:
            s = "HOLD 🟡"
        return s, float(close.iloc[-1]), df
    except:
        return None

def do_scan():
    results = []
    for p in PAIRS:
        out = signal_for(p)
        if out:
            s, price, df = out
            results.append({"Pair": p, "Price": round(price, 2), "Signal": s, "Data": df})
    if results:
        st.session_state.scan_results = results
        pick = next((r for r in results if "HOLD" not in r["Signal"]), results[0])
        st.session_state.pair = pick["Pair"]
        st.session_state.signal = pick["Signal"]
        st.session_state.price = pick["Price"]
        st.session_state.scan_df = pick["Data"]
        st.session_state.last_scan = datetime.now().strftime("%H:%M:%S")
    return results

def send_telegram(msg):
    if bot_token and chat_id:
        try:
            requests.post(f"https://api.telegram.org/bot{bot_token}/sendMessage", data={"chat_id": chat_id, "text": msg})
            st.success("Sent to Telegram!")
        except Exception as e:
            st.error(f"Telegram failed: {e}")
    else:
        st.error("Add Bot Token + Chat ID in sidebar first")

# --- STATUS ---
blocked = st.session_state.owed > BLOCK_LIMIT
st.subheader(f"Status: {'🟢 RUNNING' if st.session_state.bot_running else '🔴 STOPPED'} | Sub: {'✅ ACTIVE till ' + st.session_state.expiry if st.session_state.subscribed else '❌ NOT SUBSCRIBED'} | Owner Owed: ${st.session_state.owed:.2f} {'⛔ BLOCKED' if blocked else ''}")
st.info(f"AUTO PAIR: {st.session_state.pair} | Signal: {st.session_state.signal} | Price: ${st.session_state.price:.2f} | Stake: ${st.session_state.stake} | Last Scan: {st.session_state.last_scan}")

# --- 1. STAKE ---
st.subheader("1. Pick Stake")
cols = st.columns(9)
for i, val in enumerate([1,5,10,20,50,100,200,500,1000]):
    with cols[i]:
        label = f"${val} ✅" if st.session_state.stake == val else f"${val}"
        if st.button(label, key=f"stake_{val}", use_container_width=True):
            st.session_state.stake = val
            st.rerun()
custom = st.number_input("Or CUSTOM Stake $", value=float(st.session_state.stake))
if st.button("Set Custom Stake"):
    st.session_state.stake = custom
    st.rerun()
stake = st.session_state.stake
if stake > max_safe:
    st.error(f"⛔ Stake ${stake} > Max Safe ${max_safe:.2f} - Pick lower stake")

# --- 2. CONTROL ---
st.subheader("2. Control")
col1, col2, col3, col4 = st.columns(4)
with col1:
    if st.button("▶️ START", use_container_width=True):
        if blocked:
            st.error(f"⛔ BLOCKED - Pay Owner 10% first. Owed ${st.session_state.owed:.2f}")
        else:
            st.session_state.bot_running = True
            do_scan()
            st.session_state.history.append(f"{st.session_state.last_scan} - START {st.session_state.pair} {st.session_state.signal} ${st.session_state.price:.2f} Stake ${stake}")
            send_telegram(f"V166 START\nPair: {st.session_state.pair} {st.session_state.signal}\nPrice: ${st.session_state.price:.2f}\nStake: ${stake}\nSteps: {MAX_STEPS} Coef: {COEF}\nDeals: {DEALS_PER_TRADE}\nMT5: {mt5_login} / {mt5_server}")
            st.rerun()
with col2:
    if st.button("⏹️ STOP", use_container_width=True):
        st.session_state.bot_running = False
        send_telegram("V166 STOPPED by Owner")
        st.rerun()
with col3:
    if st.button("🔄 REFRESH", use_container_width=True):
        do_scan()
        st.rerun()
with col4:
    if st.button("🔍 SCAN - AUTO PAIR (EMA9/21 + MACD M15)", use_container_width=True):
        do_scan()
        st.rerun()

if st.session_state.scan_results:
    st.dataframe(pd.DataFrame([{k:v for k,v in r.items() if k!="Data"} for r in st.session_state.scan_results]), use_container_width=True)
    if st.session_state.scan_df is not None:
        st.line_chart(st.session_state.scan_df['Close'])

# --- 3. ADMIN / SUB / 10% / JOIN / APPROVE ---
st.subheader("3. Admin / Subscription / 10%")
c5, c6, c7, c8, c9 = st.columns(5)
with c5:
    if st.button("📊 ADMIN", use_container_width=True):
        st.session_state.show_admin = not st.session_state.show_admin
        st.session_state.show_sub = False
        st.session_state.show_10pct = False
        st.session_state.show_join = False
        st.rerun()
with c6:
    if st.button("💳 SUBSCRIPTION", use_container_width=True):
        st.session_state.show_sub = not st.session_state.show_sub
        st.session_state.show_admin = False
        st.session_state.show_10pct = False
        st.session_state.show_join = False
        st.rerun()
with c7:
    if st.button("💰 10% OWNER", use_container_width=True):
        st.session_state.show_10pct = not st.session_state.show_10pct
        st.session_state.show_admin = False
        st.session_state.show_sub = False
        st.session_state.show_join = False
        st.rerun()
with c8:
    if st.button("👥 JOIN", use_container_width=True):
        st.session_state.show_join = not st.session_state.show_join
        st.session_state.show_admin = False
        st.session_state.show_sub = False
        st.session_state.show_10pct = False
        st.rerun()
with c9:
    if st.button("✅ OWNER APPROVE & START", use_container_width=True):
        st.session_state.bot_running = True
        send_telegram(f"V166 START - APPROVED\nPair: {st.session_state.pair} {st.session_state.signal}\nPrice: ${st.session_state.price:.2f}\nStake: ${stake}\nSteps: {MAX_STEPS} Coef: {COEF}\nDeals: {DEALS_PER_TRADE}\nMT5: {mt5_login} / {mt5_server}")
        st.success("Approved!")
        st.rerun()

# --- 10% PANEL ---
if st.session_state.show_10pct:
    st.divider()
    st.subheader("💰 10% OWNER CUT - You keep 90% | Owner gets 10%")
    st.write(f"Total Profit so far: ${st.session_state.total_profit:.2f} | Owner Owed: ${st.session_state.owed:.2f}")
    if blocked:
        st.error(f"⛔ BLOCKED - You owe ${st.session_state.owed:.2f} - Pay to Mimi Pay: {MIMIPAY} then press PAID")
    profit_today = st.number_input("Enter Today's Profit $", value=0.0)
    if st.button("🧮 CALCULATE 10%", use_container_width=True):
        owner_cut = profit_today * OWNER_PCT
        you_keep = profit_today * (1-OWNER_PCT)
        st.session_state.owed += owner_cut
        st.session_state.total_profit += profit_today
        st.success(f"Profit ${profit_today:.2f} -> You Keep ${you_keep:.2f} (90%) | Owner ${owner_cut:.2f} (10%) | New Owed: ${st.session_state.owed:.2f}")
        send_telegram(f"V166 10% CALC\nProfit: ${profit_today:.2f}\nYou: ${you_keep:.2f} | Owner: ${owner_cut:.2f}\nTotal Owed: ${st.session_state.owed:.2f}")
        st.rerun()
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button(f"💰 PAY OWNER - MimiPay {MIMIPAY}", use_container_width=True):
            st.info(f"Pay exactly ${st.session_state.owed:.2f} to Mimi Pay / MoMo: {MIMIPAY}. Then send receipt to Owner and press I HAVE PAID")
    with col_b:
        if st.button("✅ I HAVE PAID - RESET OWED TO $0", use_container_width=True):
            st.session_state.owed = 0.0
            st.success("✅ Owed reset to $0 - Unblocked! Send receipt to Owner.")
            send_telegram(f"V166 OWNER PAID - {mt5_login} - Owed reset to $0")
            st.rerun()

# --- SUBSCRIPTION PANEL ---
if st.session_state.show_sub:
    st.divider()
    st.subheader("💳 SUBSCRIPTION")
    st.write(f"Status: {'✅ ACTIVE till ' + st.session_state.expiry if st.session_state.subscribed else '❌ NOT SUBSCRIBED'} | Pay to: {MIMIPAY} | ${RENEW_FEE} / 30 days")
    sc1, sc2, sc3, sc4 = st.columns(4)
    with sc1:
        if st.button("🎁 TRY DEMO FREE", use_container_width=True):
            st.session_state.subscribed = True
            st.session_state.expiry = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
            st.success(f"Demo FREE till {st.session_state.expiry}")
            st.rerun()
    with sc2:
        if st.button(f"💳 SUBSCRIBE ${RENEW_FEE}", use_container_width=True):
            st.session_state.subscribed = True
            st.session_state.expiry = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
            st.success(f"Subscribed till {st.session_state.expiry}. Pay ${RENEW_FEE} to {MIMIPAY}")
            st.rerun()
    with sc3:
        if st.button(f"🔄 RENEW ${RENEW_FEE}", use_container_width=True):
            st.session_state.subscribed = True
            st.session_state.expiry = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
            st.success(f"Renewed till {st.session_state.expiry}")
            st.rerun()
    with sc4:
        if st.button("✅ CHECK STATUS", use_container_width=True):
            if st.session_state.subscribed:
                st.success(f"✅ ACTIVE till {st.session_state.expiry}")
            else:
                st.error("❌ NOT SUBSCRIBED")

# --- ADMIN PANEL ---
if st.session_state.show_admin:
    st.divider()
    st.subheader("📊 ADMIN DASHBOARD - Owner Only")
    st.write(f"Balance: ${balance} | Max Safe: ${max_safe:.2f} | Stake: ${stake}")
    if st.session_state.owed > BLOCK_LIMIT:
        st.error(f"⛔ BLOCKED - Client owes ${st.session_state.owed:.2f}")
    else:
        st.success(f"Active - Expiry: {st.session_state.expiry} | Renew: ${RENEW_FEE} / 30 days | Mimi Pay: {MIMIPAY}")
    lost = st.number_input("Lost Deals Today", value=0, min_value=0, max_value=5)
    if lost >= 2:
        st.error("🛑 Daily Stop - 2 lost Deals reached. Bot stopped for today.")
    st.info("Trading Hours: 9am - 6pm Lagos | Daily Stop after 2 lost Deals")

# --- JOIN PANEL ---
if st.session_state.show_join:
    st.divider()
    st.subheader("👥 JOIN")
    st.markdown(f"[👉 Click to Join Telegram Group]({TELEGRAM_GROUP})")

# --- DEAL PLAN ---
st.divider()
st.subheader(f"Deal Plan - {st.session_state.pair} {st.session_state.signal} - Stake ${stake} | Coef {COEF} | Steps {MAX_STEPS} | Deals {DEALS_PER_TRADE}")
steps = []
cur = float(stake)
for i in range(1, MAX_STEPS+1):
    win = cur * PAYOUT
    steps.append({"Step": i, "Stake": round(cur,2), "Win +92%": round(win,2), "Loss": round(-cur,2)})
    cur *= COEF
st.table(pd.DataFrame(steps))
total = stake * PAYOUT * DEALS_PER_TRADE
st.success(f"If 5/5 Deals Win: Total +${total:.2f} | You Keep ${total*0.9:.2f} (90%) | Owner ${total*0.1:.2f} (10%)")

# --- HISTORY ---
st.divider()
st.subheader("📜 History")
if st.session_state.history:
    for h in reversed(st.session_state.history[-10:]):
        st.write(h)
else:
    st.write("No history yet - Press SCAN / START")

st.caption("V166 MT5 | Top Po Movement Style: Deal 1 Step 1, waiting for signal, trade in progress, Done: 5/5 | $1 = 1 USC | 5 Micro Orders per Deal")
st.caption("V166 Keep-Alive: ON - UptimeRobot pings /?health=1 every 5 mins to keep awake")
