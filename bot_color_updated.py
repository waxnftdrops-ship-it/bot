from telegram import (InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton)
from telegram.ext import CallbackQueryHandler
import random
import string
import os

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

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


PALETTE_NAMES = {
    0: "Светло-оливковый (Light Olive)",
    1: "Янтарный (Amber)",
    2: "Малахитовый (Malachite)",
    3: "Изумрудный (Emerald)",
    4: "Тихоокеанский голубой (Pacific Cyan)",
    5: "Тёмно-синий (Navy Blue)",
    6: "Электрический индиго (Electric Indigo)",
    7: "Электрический фиолетовый (Electric Purple)",
    8: "Мексиканский розовый (Mexican Pink)",
    9: "Пожарно-красный (Fire Engine)",
    10: "Бордовый (Burgundy)",
    11: "Кораллово-красный (Coral Red)",
    12: "Стальной серый (Steel Grey)",
    13: "Сосновый зелёный (Pine Green)",
    14: "Шоколадный (Chocolate)",
    15: "Чёрный (Black)",
    16: "Индиго (Indigo Dye)",
    17: "Неоново-синий (Neon Blue)",
    18: "Виноградный (Grape)",
}

# Эмодзи-подсказки для визуального обозначения цвета палитры.
PALETTE_EMOJIS = {
    0: "🫒", 1: "🟠", 2: "🟢", 3: "💚", 4: "🩵",
    5: "🔵", 6: "🟣", 7: "🟪", 8: "💗", 9: "🔴",
    10: "🍷", 11: "🟥", 12: "🩶", 13: "🌲", 14: "🟤",
    15: "⚫", 16: "🔷", 17: "🔹", 18: "🍇",
}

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


def build_nicks_message(length):
    nicks = generate_nicks(length, 20, 15)
    message = f"🖤 Юзернеймы из {length} букв с чёрной палитрой:\n\n"
    message += "\n".join("@" + nick for nick in nicks)
    message += "\n\nИндекс палитры: 15"
    return message


async def ask_to_subscribe(message, length):
    keyboard = [
        [InlineKeyboardButton("📢 Подписаться на канал", url=CHANNEL_LINK)],
        [InlineKeyboardButton("✅ Проверить подписку", callback_data=f"verify_{length}")]
    ]
    await message.reply_text(
        "🔒 Чтобы генерировать юзернеймы, подпишись на наш канал @waxdrop, "
        "а затем нажми «Проверить подписку».",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[KeyboardButton("Меню")]]
    reply_markup = ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
        input_field_placeholder="Нажми «Меню»"
    )

    await update.message.reply_text(
        "👋 Добро пожаловать в Black Nickname Generator!\n\n"
        "Нажми кнопку «Меню», чтобы выбрать длину юзернейма.\\n\\n"
        "🔎 /color ник — проверить палитру юзернейма.",
        reply_markup=reply_markup
    )


async def show_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Юзернейм из 5 букв", callback_data="length_5")],
        [InlineKeyboardButton("Юзернейм из 6 букв", callback_data="length_6")],
        [InlineKeyboardButton("Юзернейм из 7 букв", callback_data="length_7")],
        [InlineKeyboardButton("Юзернейм из 8 букв", callback_data="length_8")],
        [InlineKeyboardButton("Юзернейм из 9 букв", callback_data="length_9")],
    ]
    await update.message.reply_text(
        "🖤 Выбери длину юзернейма:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def generate_by_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    length = int(query.data.split("_")[1])

    if not await check_subscription(query.from_user.id, context):
        await ask_to_subscribe(query.message, length)
        return

    await query.message.reply_text(build_nicks_message(length))


async def verify_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    length = int(query.data.split("_")[1])

    if not await check_subscription(query.from_user.id, context):
        await query.answer(
            "Подписка пока не найдена. Подпишись на канал и попробуй ещё раз.",
            show_alert=True
        )
        return

    await query.answer("Подписка подтверждена!")
    await query.message.reply_text(
        "✅ Подписка подтверждена!\n\n" + build_nicks_message(length)
    )


async def black(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # /black = 5 букв; /black 6 = 6 букв; /black5 ... /black9
    command = update.message.text.split()[0].split("@")[0]

    try:
        if command != "/black":
            length = int(command.replace("/black", "", 1))
        elif context.args:
            length = int(context.args[0])
        else:
            length = 5
    except ValueError:
        await update.message.reply_text(
            "Укажи длину юзернейма от 5 до 9. Например: /black 6"
        )
        return

    if length not in range(5, 10):
        await update.message.reply_text(
            "Доступна длина от 5 до 9 букв. Например: /black 6"
        )
        return

    if not await check_subscription(update.effective_user.id, context):
        await ask_to_subscribe(update.message, length)
        return

    await update.message.reply_text(build_nicks_message(length))



async def color(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "Укажи юзернейм после команды.\\n"
            "Пример: /color @nickname"
        )
        return

    # Telegram username может содержать латинские буквы, цифры и подчёркивания.
    # @ в начале необязателен; регистр не влияет на вычисление палитры.
    nickname = context.args[0].strip()
    if nickname.startswith("@"):
        nickname = nickname[1:]
    nickname = nickname.lower()

    if not nickname or not nickname.isascii() or any(
        not (char.isalnum() or char == "_") for char in nickname
    ):
        await update.message.reply_text(
            "❌ Введи корректный юзернейм: латинские буквы, цифры и подчёркивания.\\n"
            "Пример: /color @nickname"
        )
        return

    palette = get_palette(nickname)
    color_name = PALETTE_NAMES[palette]

    color_emoji = PALETTE_EMOJIS[palette]
    await update.message.reply_text(
        f"Цвет: {color_emoji} {color_name}\n"
        f"Индекс палитры: {palette} из 19"
    )


async def menu_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "Меню":
        await show_menu(update, context)


def main():
    if not TOKEN:
        raise RuntimeError("Не указан BOT_TOKEN")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("color", color))
    app.add_handler(CallbackQueryHandler(verify_subscription, pattern=r"^verify_[5-9]$"))
    app.add_handler(CallbackQueryHandler(generate_by_button, pattern=r"^length_[5-9]$"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, menu_text))
    app.add_handler(
        CommandHandler(
            ["black", "black5", "black6", "black7", "black8", "black9"],
            black
        )
    )

    print("Бот запущен!")
    app.run_polling()

if __name__ == "__main__":
    main()
