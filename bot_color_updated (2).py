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


# Подборка цельных английских слов для генерации осмысленных юзернеймов.
# Каждое слово имеет ровно указанное количество букв.
MEANINGFUL_WORDS = {
    5: [
        "dream", "flame", "light", "storm", "cloud", "peace", "heart", "smile",
        "brave", "magic", "night", "sunny", "happy", "world", "space", "angel",
        "ocean", "river", "shine", "sweet", "charm", "trust", "power", "vivid",
        "bliss", "glory", "pride", "quest", "faith", "fresh", "adore", "alive",
        "actor", "adept", "arena", "bleak", "bring", "buyer", "cacao", "caddy",
        "cloth", "coach", "crisp", "fence", "first", "grass", "great", "limit",
        "mouth", "onion", "other", "paper", "party", "pearl", "point", "relax",
        "rural", "shirt", "smoke", "stage", "stuff", "taste",
    ],
    6: [
        "shadow", "silver", "golden", "flower", "winter", "summer", "beauty", "spirit",
        "hunter", "legend", "wonder", "bright", "gentle", "cosmic", "dragon", "forest",
        "planet", "sunset", "sunrise", "velvet", "energy", "freedom", "secret", "divine",
        "frozen", "breeze", "galaxy", "marvel", "thrive", "blessed", "serene", "unique",
        "babble", "beyond", "bikini", "bishop", "bullet", "cheese", "create", "dollar",
        "double", "effort", "either", "female", "honest", "hungry", "infant", "jungle",
        "lesson", "minute", "moment", "monkey", "pepper", "prison", "target", "vendor",
    ],
    7: [
        "destiny", "harmony", "crystal", "mystery", "phoenix", "inspire", "eternal", "heavenly",
        "journey", "captain", "diamond", "kingdom", "silence", "miracle", "warrior", "freedom",
        "horizon", "fantasy", "passion", "radiant", "stellar", "fortune", "victory", "whisper",
        "amazing", "infinite", "cherish", "blossom", "ancient", "sunbeam", "glacier", "emerald",
        "ceiling", "primary", "program", "brittle", "broaden", "broadly", "buffets", "bullish",
        "canasta", "capsize", "chagrin", "changes", "chasten", "chipper", "citadel", "clashes",
        "cleanse", "climbed", "combats", "comment", "compose", "content", "copilot", "cordial",
        "craving", "cynical", "dabbles", "dairies", "debased", "deflate", "deplete", "derives",
        "devotes", "disrupt", "distill", "donates", "donning", "doorway",
    ],
    8: [
        "sunshine", "moonlight", "starlight", "guardian", "wildfire", "paradise", "velocity", "infinity",
        "treasure", "magnetic", "warriors", "creative", "fearless", "charming", "powerful", "colorful",
        "happiness", "midnight", "universe", "radiance", "serenity", "blessing", "champion", "daydream",
        "overcome", "mystical", "peaceful", "precious", "freedom", "evermore", "adventure", "firebird",
        "increase", "language", "cannibal", "cardigan", "carriage", "carriers", "catwoman", "celerity",
        "chlorine", "clusters", "coliseum", "colonies", "combined", "composts", "conserve", "counters",
        "crackles", "criteria", "critique", "cronyism", "customer", "dangling", "daydream", "deadbeat",
        "decimate", "desolate", "destined", "dislikes", "doggedly", "doormats", "dreadful", "drooling",
        "earphone", "ecstatic", "elegance", "epilogue", "epiphany", "euphoria", "evolving", "exploits",
        "facility", "faithful", "fearsome", "felonies",
    ],
    9: [
        "beautiful", "butterfly", "adventure", "wonderful", "brilliant", "dreamland", "moonstone", "evergreen",
        "happiness", "inspiring", "legendary", "sunflower", "fantastic", "blueberry", "supernova", "unlimited",
        "waterfall", "nightfall", "firelight", "carefully", "excellent", "sparkling", "daydreams", "magically",
        "moonlight", "starshine", "sunbeams", "afterglow", "wonderous", "pineapple", "raindrops", "symphony",
        "cheekbone", "chrysalis", "cinematic", "cognitive", "continent", "coattails", "cocktails", "completed",
        "computing", "confirmed", "detergent", "disguised", "distrusts", "dixieland", "downgrade", "dreamlike",
        "drumstick", "eavesdrop", "enclosure", "encourage", "enjoyment", "euphemism", "extensive", "falsehood",
        "fantasize", "favorable", "feudalism", "flashback", "foolhardy", "formulate", "fractures", "frankness",
        "furloughs", "goosefish", "governing", "graceless", "guacamole", "guiltless", "gyroscope", "hairstyle",
        "healthier",
    ],
}


def generate_meaningful_nicks(length, count=20):
    # Осмысленные слова также должны соответствовать чёрной палитре (индекс 15).
    words = sorted({
        word.strip().lower()
        for word in MEANINGFUL_WORDS[length]
        if len(word.strip()) == length and get_palette(word.strip()) == 15
    })
    random.shuffle(words)
    return words[:count]


def build_nicks_message(length, mode="random"):
    if mode == "meaning":
        nicks = generate_meaningful_nicks(length, 20)
        message = f"🖤 Осмысленные юзернеймы из {length} букв с чёрной палитрой:\n\n"
        message += "\n".join("@" + nick for nick in nicks)
        message += "\n\nЭто цельные английские слова с индексом палитры 15 (чёрный)."
        return message

    nicks = generate_nicks(length, 20, 15)
    message = f"🖤 Юзернеймы из {length} букв с чёрной палитрой:\n\n"
    message += "\n".join("@" + nick for nick in nicks)
    message += "\n\nИндекс палитры: 15"
    return message


async def ask_to_subscribe(message, length, mode="random"):
    keyboard = [
        [InlineKeyboardButton("📢 Подписаться на канал", url=CHANNEL_LINK)],
        [InlineKeyboardButton("✅ Проверить подписку", callback_data=f"verify_{mode}_{length}")]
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
        "Привет! Я генератор юзернеймов. 🖤\n\n"
        "Команды:\n"
        "/color @username — проверить цвет и индекс палитры ника.\n\n"
        "В меню выбери подходящую длину юзернейма — от 5 до 9 букв, "
        "а также тип генерации: случайные буквы или осмысленное слово.\n\n"
        "Все сгенерированные варианты соответствуют чёрной палитре.\n"
        "Нажми «Меню», чтобы начать.",
        reply_markup=reply_markup
    )


async def show_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = []
    for length in range(5, 10):
        keyboard.append([InlineKeyboardButton(
            f"Юзернейм из {length} букв", callback_data=f"length_{length}"
        )])
        keyboard.append([InlineKeyboardButton(
            f"Юзернейм из {length} букв (осмысленное слово)",
            callback_data=f"meaning_{length}"
        )])
    await update.message.reply_text(
        "🖤 Выбери длину юзернейма:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def generate_by_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    mode, length_text = query.data.split("_")
    length = int(length_text)
    mode = "meaning" if mode == "meaning" else "random"

    if not await check_subscription(query.from_user.id, context):
        await ask_to_subscribe(query.message, length, mode)
        return

    await query.message.reply_text(build_nicks_message(length, mode))


async def verify_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    _, mode, length_text = query.data.split("_")
    length = int(length_text)
    mode = "meaning" if mode == "meaning" else "random"

    if not await check_subscription(query.from_user.id, context):
        await query.answer(
            "Подписка пока не найдена. Подпишись на канал и попробуй ещё раз.",
            show_alert=True
        )
        return

    await query.answer("Подписка подтверждена!")
    await query.message.reply_text(
        "✅ Подписка подтверждена!\n\n" + build_nicks_message(length, mode)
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

    await update.message.reply_text(build_nicks_message(length, "random"))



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
    app.add_handler(CallbackQueryHandler(verify_subscription, pattern=r"^verify_(random|meaning)_[5-9]$"))
    app.add_handler(CallbackQueryHandler(generate_by_button, pattern=r"^(length|meaning)_[5-9]$"))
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
