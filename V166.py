import os
import telebot
from telebot import types
from flask import Flask
from threading import Thread

app = Flask(__name__)
@app.route('/')
def home():
    return "V166 Bot is alive!"
def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
Thread(target=run_web, daemon=True).start()

BOT_TOKEN = os.environ.get("BOT_TOKEN", "PUT_YOUR_BOT_TOKEN_HERE")
ADMIN_ID = 9075375859
EXNESS_LINK = "https://one.exnessonelink.com/a/6hsdtwnl5j"
TELEGRAM_GROUP_LINK = "https://t.me/"

bot = telebot.TeleBot(BOT_TOKEN)

state = {
    "balance": 1000.00, "stake": 100.00, "mode": "DEMO",
    "step": 0, "coeff": 2.2, "micros": 5, "status": "STOPPED",
    "renewal": "$20 / ₦30,000", "mt5_connected": False,
    "users": {},
    "pending_broadcast": False
}

def max_safe_stake():
    return round(state["balance"] / 8.04, 2)

# FIX 1: ADMIN NEVER SHOWS AS VIP
def dashboard_text(user_id=None):
    is_vip = False
    if user_id and user_id in state["users"] and user_id != ADMIN_ID:
        is_vip = state["users"][user_id].get("vip", False)
    vip_line = "⭐ VIP ACCESS - No Exness Link Needed ✅\n" if is_vip else ""
    return (
        f"{vip_line}"
        f"Balance: ${state['balance']:.2f}\n"
        f"Stake: ${state['stake']:.2f}\n"
        f"Max Safe Stake: ${max_safe_stake():.2f} (Balance / 8.04)\n"
        f"Mode: {state['mode']} | Step: {state['step']}/3 | Coeff: {state['coeff']} | Micros: {state['micros']}\n"
        f"Status: {'🟢 RUNNING' if state['status']=='RUNNING' else '🔴 STOPPED'}\n\n"
        f"Renewal: {'FREE - VIP ⭐' if is_vip else state['renewal']}"
    )

def main_keyboard(user_id):
    is_admin = (user_id == ADMIN_ID)
    kb = types.InlineKeyboardMarkup(row_width=1)
    kb.add(types.InlineKeyboardButton("🔗 STEP 1: Open Exness Account - Create MT5", url=EXNESS_LINK))
    kb.add(types.InlineKeyboardButton("🧪 TRY DEMO FREE", callback_data="demo"))
    kb.add(types.InlineKeyboardButton("🔗 STEP 2: CONNECT MT5", callback_data="connect_mt5"))
    kb.row(
        types.InlineKeyboardButton("💰 $1", callback_data="stake_1"),
        types.InlineKeyboardButton("💰 $5", callback_data="stake_5"),
        types.InlineKeyboardButton("💰 $100", callback_data="stake_100"),
    )
    kb.row(
        types.InlineKeyboardButton("💰 $1000", callback_data="stake_1000"),
        types.InlineKeyboardButton("💰 Custom", callback_data="stake_custom"),
    )
    kb.row(
        types.InlineKeyboardButton("▶️ START", callback_data="start"),
        types.InlineKeyboardButton("⏹️ STOP", callback_data="stop"),
    )
    kb.add(types.InlineKeyboardButton("🔄 REFRESH", callback_data="refresh"))
    kb.add(types.InlineKeyboardButton("📱 JOIN TELEGRAM", url=TELEGRAM_GROUP_LINK))
    if is_admin:
        kb.add(types.InlineKeyboardButton("👑 ADMIN DASHBOARD", callback_data="admin"))
    return kb

def bottom_keyboard():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("📊 Get Signal", "📈 MT5 Status")
    kb.row("⚙️ Settings", "❓ Help")
    return kb

def admin_keyboard():
    kb = types.InlineKeyboardMarkup(row_width=1)
    kb.add(types.InlineKeyboardButton("👥 View Users - Block / VIP", callback_data="adm_users"))
    kb.add(types.InlineKeyboardButton("📢 Broadcast Message", callback_data="adm_broadcast"))
    kb.add(types.InlineKeyboardButton("💰 Set Renewal Price", callback_data="adm_renewal"))
    kb.add(types.InlineKeyboardButton("📊 Bot Stats", callback_data="adm_stats"))
    kb.add(types.InlineKeyboardButton("🔄 Refresh Admin", callback_data="admin"))
    kb.add(types.InlineKeyboardButton("⬅️ Back to My Dashboard", callback_data="back_dashboard"))
    return kb

# FIX 2: ADMIN NOT IN LIST - CAN'T BLOCK/VIP YOURSELF
def users_keyboard():
    kb = types.InlineKeyboardMarkup(row_width=1)
    found = False
    for uid, u in list(state["users"].items()):
        if uid == ADMIN_ID:
            continue
        found = True
        name = f"{u['name']} {u['username']}"
        if u.get("vip"):
            kb.add(types.InlineKeyboardButton(f"⭐ VIP ✅ {name} - Tap to REMOVE VIP", callback_data=f"vipoff_{uid}"))
        else:
            kb.add(types.InlineKeyboardButton(f"⭐ {name} - Tap to GIVE VIP (Free, No Link)", callback_data=f"vipon_{uid}"))
        if u.get("blocked"):
            kb.add(types.InlineKeyboardButton(f"🚫 BLOCKED - {name} - Tap to UNBLOCK", callback_data=f"unblock_{uid}"))
        else:
            kb.add(types.InlineKeyboardButton(f"✅ {name} - Tap to BLOCK", callback_data=f"block_{uid}"))
        kb.add(types.InlineKeyboardButton("────────────", callback_data="adm_users"))
    if not found:
        kb.add(types.InlineKeyboardButton("No other users yet - only you (Admin)", callback_data="admin"))
    kb.add(types.InlineKeyboardButton("⬅️ Back to Admin", callback_data="admin"))
    return kb

def admin_text():
    total = len([u for uid in state["users"] if uid != ADMIN_ID])
    blocked = sum(1 for uid, u in state["users"].items() if uid != ADMIN_ID and u.get("blocked"))
    vip = sum(1 for uid, u in state["users"].items() if uid != ADMIN_ID and u.get("vip"))
    return (
        f"👑 ADMIN DASHBOARD\n\n"
        f"Total Users: {total} (Admin not counted)\n"
        f"VIP / Family: {vip} ⭐\n"
        f"Blocked: {blocked}\n"
        f"Balance: ${state['balance']:.2f}\n"
        f"Stake: ${state['stake']:.2f}\n"
        f"Mode: {state['mode']} | Status: {state['status']}\n"
        f"MT5: {'Connected ✅' if state['mt5_connected'] else 'Not Connected ❌'}\n"
        f"Renewal: {state['renewal']}\n\n"
        f"Choose what you want to do below 👇"
    )

WELCOME_TEXT = (
    "👋 Welcome to My Gold Radar!\n\n"
    "HOW TO START:\n"
    "1️⃣ STEP 1: Tap 'Open Exness Account' - Create account with MY link ONLY\n"
    "If you use another link, bot will NOT work.\n"
    "2️⃣ Inside Exness, Create MT5 Account\n"
    "3️⃣ STEP 2: Tap 'CONNECT MT5' and send Login, Password & Server\n"
    "4️⃣ Choose Stake, tap START\n\n"
    "🧪 No account yet? Tap TRY DEMO FREE"
)

WELCOME_VIP = (
    "⭐ You have VIP ACCESS!\n\n"
    "You do NOT need Exness link.\n"
    "You do NOT need to pay subscription.\n"
    "You can use the bot FREE.\n\n"
    "Just choose Stake and tap START ✅"
)

# FIX 3: ADMIN AUTO-CLEARS VIP ON /start
@bot.message_handler(commands=['start'])
def start_cmd(message):
    uid = message.from_user.id
    old = state["users"].get(uid, {})
    if uid == ADMIN_ID:
        vip = False
        blocked = False
    else:
        vip = old.get("vip", False)
        blocked = old.get("blocked", False)
    state["users"][uid] = {
        "name": message.from_user.first_name or "User",
        "username": "@" + (message.from_user.username or "no_username"),
        "blocked": blocked,
        "vip": vip
    }
    if blocked:
        bot.send_message(message.chat.id, "⛔ You are blocked. Contact Admin.")
        return
    if vip:
        bot.send_message(message.chat.id, WELCOME_VIP)
    else:
        bot.send_message(message.chat.id, WELCOME_TEXT)
    bot.send_message(message.chat.id, dashboard_text(uid), reply_markup=main_keyboard(uid))
    bot.send_message(message.chat.id, "Use the buttons below 👇", reply_markup=bottom_keyboard())

@bot.callback_query_handler(func=lambda c: True)
def callbacks(call):
    data = call.data
    chat_id = call.message.chat.id
    user_id = call.from_user.id
    is_admin = (user_id == ADMIN_ID)

    if data == "admin":
        if not is_admin:
            bot.answer_callback_query(call.id, "❌ Admin Only", show_alert=True)
            return
        bot.edit_message_text(admin_text(), chat_id, call.message.message_id, reply_markup=admin_keyboard())
        bot.answer_callback_query(call.id)
        return

    if data.startswith("vipon_"):
        if not is_admin: return
        target = int(data.replace("vipon_", ""))
        if target == ADMIN_ID: return
        if target in state["users"]:
            state["users"][target]["vip"] = True
            try: bot.send_message(target, "⭐ Congratulations! Admin gave you VIP ACCESS ✅\nYou no longer need Exness link or subscription. Send /start to see your VIP dashboard.")
            except: pass
            bot.answer_callback_query(call.id, f"Gave VIP to {state['users'][target]['name']} ⭐")
            bot.edit_message_text("👥 USERS LIST - Tap to Block / VIP 👇", chat_id, call.message.message_id, reply_markup=users_keyboard())
        return

    if data.startswith("vipoff_"):
        if not is_admin: return
        target = int(data.replace("vipoff_", ""))
        if target in state["users"]:
            state["users"][target]["vip"] = False
            try: bot.send_message(target, "Your VIP access was removed. You now need Exness link + subscription.")
            except: pass
            bot.answer_callback_query(call.id, f"Removed VIP from {state['users'][target]['name']}")
            bot.edit_message_text("👥 USERS LIST - Tap to Block / VIP 👇", chat_id, call.message.message_id, reply_markup=users_keyboard())
        return

    if data.startswith("block_"):
        if not is_admin: return
        target = int(data.replace("block_", ""))
        if target == ADMIN_ID: return
        if target in state["users"]:
            state["users"][target]["blocked"] = True
            try: bot.send_message(target, "⛔ You have been blocked by Admin.")
            except: pass
            bot.answer_callback_query(call.id, f"Blocked {state['users'][target]['name']} 🚫")
            bot.edit_message_text("👥 USERS LIST - Tap to Block / VIP 👇", chat_id, call.message.message_id, reply_markup=users_keyboard())
        return

    if data.startswith("unblock_"):
        if not is_admin: return
        target = int(data.replace("unblock_", ""))
        if target in state["users"]:
            state["users"][target]["blocked"] = False
            try: bot.send_message(target, "✅ You have been unblocked. Send /start")
            except: pass
            bot.answer_callback_query(call.id, f"Unblocked {state['users'][target]['name']} ✅")
            bot.edit_message_text("👥 USERS LIST - Tap to Block / VIP 👇", chat_id, call.message.message_id, reply_markup=users_keyboard())
        return

    if data == "adm_users":
        if not is_admin: return
        bot.send_message(chat_id, "👥 USERS LIST - Tap to Block / VIP 👇", reply_markup=users_keyboard())
        bot.answer_callback_query(call.id)
        return

    if data == "adm_stats":
        if not is_admin: return
        bot.send_message(chat_id, admin_text())
        bot.answer_callback_query(call.id)
        return

    if data == "adm_broadcast":
        if not is_admin: return
        state["pending_broadcast"] = True
        bot.send_message(chat_id, "📢 BROADCAST\n\nSend the message you want to send to ALL users now.")
        bot.answer_callback_query(call.id)
        return

    if data == "adm_renewal":
        if not is_admin: return
        bot.send_message(chat_id, "💰 SET RENEWAL\n\nSend: `RENEWAL $25 / ₦35,000`")
        bot.answer_callback_query(call.id)
        return

    if data == "back_dashboard":
        bot.edit_message_text(dashboard_text(user_id), chat_id, call.message.message_id, reply_markup=main_keyboard(user_id))
        bot.answer_callback_query(call.id)
        return

    if data == "start":
        is_vip = state["users"].get(user_id, {}).get("vip", False) if user_id != ADMIN_ID else True
        if not is_vip and not state["mt5_connected"] and state["mode"] != "DEMO":
            bot.answer_callback_query(call.id, "⚠️ Connect MT5 first or Try DEMO FREE. VIP users are exempt.", show_alert=True)
            return
        state["status"] = "RUNNING"
        bot.answer_callback_query(call.id, "Bot STARTED 🟢")
    elif data == "stop":
        state["status"] = "STOPPED"
        bot.answer_callback_query(call.id, "Bot STOPPED 🔴")
    elif data == "refresh":
        bot.answer_callback_query(call.id, "Refreshed 🔄")
    elif data == "demo":
        state["mode"] = "DEMO"; state["balance"] = 1000.00; state["status"] = "STOPPED"
        bot.answer_callback_query(call.id, "DEMO Mode Activated - $1000 Demo Balance")
    elif data == "connect_mt5":
        bot.send_message(chat_id, "🔗 STEP 2: CONNECT MT5\n\nDid you do STEP 1 with MY Exness link?\nIf YES, send:\n`LOGIN PASSWORD SERVER`", parse_mode="Markdown")
        bot.answer_callback_query(call.id)
        return
    elif data.startswith("stake_"):
        if data == "stake_1": state["stake"] = 1
        elif data == "stake_5": state["stake"] = 5
        elif data == "stake_100": state["stake"] = 100
        elif data == "stake_1000": state["stake"] = 1000
        elif data == "stake_custom":
            bot.send_message(chat_id, "Send your custom stake amount. Example: 50")
            bot.answer_callback_query(call.id)
            return
        bot.answer_callback_query(call.id, f"Stake set to ${state['stake']}")
    try:
        bot.edit_message_text(dashboard_text(user_id), chat_id, call.message.message_id, reply_markup=main_keyboard(user_id))
    except:
        pass

@bot.message_handler(func=lambda m: m.text == "📊 Get Signal")
def get_signal(message):
    bot.reply_to(message, "📊 V166 SIGNAL\nPair: XAUUSD (GOLD)\nDirection: BUY\nEntry: 2650.00\nTP: 2660.00\nSL: 2645.00")

@bot.message_handler(func=lambda m: m.text == "📈 MT5 Status")
def mt5_status(message):
    bot.reply_to(message, f"📈 MT5 Status: {'Connected ✅' if state['mt5_connected'] else 'Not Connected ❌'}\nMode: {state['mode']}")

@bot.message_handler(func=lambda m: m.text == "⚙️ Settings")
def settings(message):
    bot.reply_to(message, f"⚙️ Settings\nBalance: ${state['balance']:.2f}\nStake: ${state['stake']:.2f}\nMode: {state['mode']}")

@bot.message_handler(func=lambda m: m.text == "❓ Help")
def help_cmd(message):
    bot.reply_to(message, WELCOME_TEXT)

@bot.message_handler(func=lambda m: True)
def all_msg(message):
    uid = message.from_user.id
    text = message.text or ""
    if uid == ADMIN_ID:
        if text.startswith("RENEWAL "):
            state["renewal"] = text.replace("RENEWAL ", "").strip()
            bot.reply_to(message, f"Renewal updated to: {state['renewal']}")
            return
        if state.get("pending_broadcast"):
            state["pending_broadcast"] = False
            count = 0
            for target in list(state["users"].keys()):
                if target == ADMIN_ID: continue
                try:
                    bot.send_message(target, f"📢 ADMIN MESSAGE:\n\n{text}")
                    count += 1
                except:
                    pass
            bot.reply_to(message, f"Broadcast sent to {count} users ✅")
            return
    try:
        amount = float(text.replace("$","").strip())
        if 1 <= amount <= 10000:
            state["stake"] = amount
            bot.send_message(message.chat.id, dashboard_text(uid), reply_markup=main_keyboard(uid))
            return
    except:
        pass
    bot.reply_to(message, "Use the buttons 👇", reply_markup=bottom_keyboard())

print("V166 Bot running - My Gold Radar")
bot.infinity_polling()
