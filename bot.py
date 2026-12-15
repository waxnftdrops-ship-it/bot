from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import CallbackQueryHandler
import random
import string
import os

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL = "@waxdrop"
CHANNEL_LINK = "https://t.me/waxdrop"

def java_hash(name):
    h = 0
    for char in name.lower():
        h = (31 * h + ord(char)) & 0xFFFFFFFF

    if h >= 0x80000000:
        h -= 0x100000000

    return h

def get_palette(name):
    return java_hash(name) % 19
async def check_subscription(user_id, context):
    try:
        member = await context.bot.get_chat_member(
            chat_id=CHANNEL,
            user_id=user_id
        )

        return (
            member.status in ["creator", "administrator", "member"]
            or (
                member.status == "restricted"
                and member.is_member
            )
        )

    except Exception as e:
        print("Ошибка проверки:", e)
        return False

def generate_nicks(length=5, count=20, palette=15):
    results = set()

    while len(results) < count:
        nickname = ''.join(
            random.choices(string.ascii_lowercase, k=length)
        )

        if get_palette(nickname) == palette:
            results.add(nickname)

    return sorted(results)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Добро пожаловать в Black Nickname Generator!\n\n"
        "Здесь ты можешь сгенерировать красивые и уникальные ники для себя.\n\n"
        "⚡ Доступные команды:\n\n"
        "🚀 /start — запустить бота\n"
        "🎲 /black — сгенерировать 15 случайных никнеймов.\n\n"
        "Приятного использования! 🖤"
    )

async def black(update: Update, context: ContextTypes.DEFAULT_TYPE):
    nicks = generate_nicks(5, 20, 15)

    message = "🖤 Ники с черной палитрой:\n\n"
    message += "\n".join("@" + nick for nick in nicks)
    message += "\n\nИндекс палитры: 15"

    await update.message.reply_text(message)

def main():
    if not TOKEN:
        raise RuntimeError("Не указан BOT_TOKEN")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("black", black))

    print("Бот запущен!")
    app.run_polling()

if __name__ == "__main__":
    main()
