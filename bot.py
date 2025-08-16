import os
import random
import string
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_USERNAME = os.getenv("CHANNEL_USERNAME")

file_store = {}

def generate_id(length=8):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

def start(update: Update, context: CallbackContext):
    args = context.args
    if args:
        unique_id = args[0]
        if unique_id in file_store:
            try:
                member = context.bot.get_chat_member(CHANNEL_USERNAME, update.effective_user.id)
                if member.status in ["member", "administrator", "creator"]:
                    file_id = file_store[unique_id]
                    context.bot.send_document(chat_id=update.effective_chat.id, document=file_id)
                else:
                    ask_to_join(update)
            except:
                ask_to_join(update)
        else:
            update.message.reply_text("❌ Link expired or invalid.")
    else:
        update.message.reply_text("👋 Send me a file and I’ll give you a unique link to share.")

def save_file(update: Update, context: CallbackContext):
    if update.message.document:
        file_id = update.message.document.file_id
        unique_id = generate_id()
        file_store[unique_id] = file_id
        link = f"https://t.me/{context.bot.username}?start={unique_id}"
        update.message.reply_text(f"✅ File saved!\nHere’s your link:\n{link}")

def ask_to_join(update: Update):
    keyboard = [[InlineKeyboardButton("📢 Join Channel", url=f"https://t.me/{CHANNEL_USERNAME[1:]}")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    update.message.reply_text("⚠️ Pehle hamara channel join karo phir dobara link click karo.", reply_markup=reply_markup)

def main():
    if not TOKEN or not CHANNEL_USERNAME:
        print("❌ BOT_TOKEN or CHANNEL_USERNAME missing. Set environment variables in Render.")
        return

    updater = Updater(TOKEN, use_context=True)
    dp = updater.dispatcher
    dp.add_handler(CommandHandler("start", start, pass_args=True))
    dp.add_handler(MessageHandler(Filters.document, save_file))
    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()
