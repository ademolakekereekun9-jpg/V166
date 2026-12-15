import os
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

ADMIN_ID = 9075375859
ADMIN_DASHBOARD_URL = "https://v166-2.onrender.com"
BOT_TOKEN = os.getenv("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    keyboard = [
        [InlineKeyboardButton("▶️ START", callback_data="start")],
        [InlineKeyboardButton("⏹️ STOP", callback_data="stop")],
    ]

    # ONLY admin sees dashboard
    if user.id == ADMIN_ID:
        keyboard.append([InlineKeyboardButton("🔐 ADMIN DASHBOARD", url=ADMIN_DASHBOARD_URL)])

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "✅ Bot Started\nV166 START\nPair: XAUUSD HOLD\nPrice: $3737.60",
        reply_markup=reply_markup
    )

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "start":
        await query.edit_message_text("▶️ Bot Running...")
    elif query.data == "stop":
        await query.edit_message_text("⏹️ Bot Stopped...")

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.run_polling()

if __name__ == "__main__":
    main()
