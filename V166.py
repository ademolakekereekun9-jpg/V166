from flask import Flask
import threading

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is alive"

def run_web():
    app.run(host="0.0.0.0", port=10000)

threading.Thread(target=run_web, daemon=True).start()
# V166 - Telegram Bot for Exness MT5
# Owner: 9075375859
# Coefficient 2.2 x 3 Steps | 5 Micros | Max Stake = Balance / 8.04

import nest_asyncio
nest_asyncio.apply()
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# --- PUT YOUR NEW TOKEN HERE FROM BotFather ---
TOKEN = "9229639508:AAHy7DMxgZH6Q3rWNlJAiNcgltypExpVQcs"
OWNER_ID = 9075375859
GROUP_LINK = "https:https://t.me/naC66hU4ZjVk"
RENEWAL_USD = 20
RENEWAL_NGN = 30000

users = {}

def get_user(uid):
    if uid not in users:
        users[uid] = {"balance": 1000.0, "stake": 100.0, "mode": "DEMO", "approved": False, "running": False, "step": 0}
    return users[uid]

def max_safe(balance):
    return round(balance / 8.04, 2)

def main_menu(uid):
    u = get_user(uid)
    kb = [
        [InlineKeyboardButton("🔗 Open Exness Account - Create MT5", url="https://one.exnessonelink.com/a/6hsdtwnl5j")],
        [InlineKeyboardButton("🧪 TRY DEMO FREE", callback_data="demo")],
        [InlineKeyboardButton("🔗 CONNECT MT5", callback_data="connect")],
        [InlineKeyboardButton("💰 $1", callback_data="stake_1"),
         InlineKeyboardButton("💰 $5", callback_data="stake_5"),
         InlineKeyboardButton("💰 $100", callback_data="stake_100")],
        [InlineKeyboardButton("💰 $1000", callback_data="stake_1000"),
         InlineKeyboardButton("💰 Custom", callback_data="stake_custom")],
        [InlineKeyboardButton("▶️ START", callback_data="start"),
         InlineKeyboardButton("⏹️ STOP", callback_data="stop")],
        [InlineKeyboardButton("🔄 REFRESH", callback_data="refresh")],
        [InlineKeyboardButton("📲 JOIN TELEGRAM", url=GROUP_LINK)],
    ]
    if uid == OWNER_ID:
        kb.append([InlineKeyboardButton("👑 ADMIN DASHBOARD", callback_data="admin")])
    return InlineKeyboardMarkup(kb)

def menu_text(uid):
    u = get_user(uid)
    return (
        f"🤖 **V166 Bot**\n\n"
        f"Balance: ${u['balance']:.2f}\n"
        f"Stake: ${u['stake']:.2f}\n"
        f"Max Safe Stake: ${max_safe(u['balance']):.2f} (Balance / 8.04)\n"
        f"Mode: {u['mode']} | Step: {u['step']}/3 | Coeff: 2.2 | Micros: 5\n"
        f"Status: {'🟢 RUNNING' if u['running'] else '🔴 STOPPED'}\n\n"
        f"Renewal: $20 / ₦{RENEWAL_NGN:,}"
    )

async def start_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    await update.message.reply_text(menu_text(uid), reply_markup=main_menu(uid), parse_mode="Markdown")

async def button(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    u = get_user(uid)
    data = q.data

    if data == "demo":
        u["mode"] = "DEMO"
        u["approved"] = True
        await q.edit_message_text("🧪 DEMO Activated - FREE till Real. Press START to test.", reply_markup=main_menu(uid))
    elif data == "connect":
        await q.edit_message_text("🔗 Send your MT5 details like this:\n\n`LOGIN: 12345678\nPASSWORD: xxx\nSERVER: Exness-MT5Real`", reply_markup=main_menu(uid), parse_mode="Markdown")
    elif data.startswith("stake_"):
        if data == "stake_custom":
            await q.edit_message_text("Type your custom stake, e.g: `250`", reply_markup=main_menu(uid), parse_mode="Markdown")
        else:
            val = float(data.split("_")[1])
            if val > max_safe(u["balance"]):
                await q.edit_message_text(f"⚠️ Stake ${val} > Max Safe ${max_safe(u['balance'])}.\nChoose lower stake.", reply_markup=main_menu(uid))
            else:
                u["stake"] = val
                await q.edit_message_text(f"✅ Stake set to ${val}", reply_markup=main_menu(uid))
    elif data == "start":
        if u["mode"] == "REAL" and not u["approved"]:
            await q.edit_message_text("⏳ Waiting for Owner Approval. Owner will approve.", reply_markup=main_menu(uid))
            try:
                await ctx.bot.send_message(OWNER_ID, f"⚠️ New REAL approval request from {uid}")
            except:
                pass
        else:
            u["running"] = True
            u["step"] = 0
            await q.edit_message_text(f"🟢 STARTED in {u['mode']} mode\nStake: ${u['stake']}\nPress STOP to stop.", reply_markup=main_menu(uid))
    elif data == "stop":
        u["running"] = False
        await q.edit_message_text("⏹️ STOPPED.", reply_markup=main_menu(uid))
    elif data == "refresh":
        await q.edit_message_text(menu_text(uid), reply_markup=main_menu(uid), parse_mode="Markdown")
    elif data == "admin":
        if uid != OWNER_ID:
            await q.edit_message_text("⛔ Only Owner can view Admin.", reply_markup=main_menu(uid))
        else:
            total = len(users)
            running = sum(1 for x in users.values() if x["running"])
            text = f"👑 **ADMIN DASHBOARD**\n\nTotal Users: {total}\nRunning: {running}\nRenewal: $20 / ₦30,000"
            await q.edit_message_text(text, reply_markup=main_menu(uid), parse_mode="Markdown")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CallbackQueryHandler(button))
    print("V166 Bot Running...")
    app.run_polling()

if __name__ == "__main__":
    main()
