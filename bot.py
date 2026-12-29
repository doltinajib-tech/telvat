import os
import time
import threading
from urllib.parse import quote_plus

import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# ================= CONFIG =================

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID", "")
AUTO_POST_HOURS = int(os.getenv("AUTO_POST_HOURS", "6"))

if not TOKEN:
    raise ValueError("BOT_TOKEN is missing!")

bot = telebot.TeleBot(TOKEN, parse_mode="HTML")

users = {}

# ================= LANGUAGES =================

TEXTS = {
    "fa": {
        "welcome": "سلام! 👋\nبه ربات جستجوی کار و خانه خوش آمدید.\n\nکشور موردنظر را انتخاب کنید:",
        "country": "کشور را انتخاب کنید:",
        "type": "چه چیزی جستجو می‌کنید؟",
        "job": "💼 جستجوی کار",
        "home": "🏠 جستجوی خانه",
        "city": "🏙 نام شهر را به انگلیسی یا زبان محلی وارد کنید:",
        "results": "🔎 نتایج جستجو برای <b>{city}</b>",
        "open": "🔗 جستجو در {site}",
        "back": "🔙 بازگشت",
        "share": "📤 اشتراک‌گذاری ربات",
        "language": "🌍 انتخاب زبان",
        "done": "برای جستجوی جدید از منوی اصلی استفاده کنید.",
        "error": "مشکلی پیش آمد. دوباره تلاش کنید."
    },
    "de": {
        "welcome": "Hallo! 👋\nWillkommen beim Job- und Wohnungsbot.\n\nBitte wählen Sie ein Land:",
        "country": "Bitte wählen Sie ein Land:",
        "type": "Was möchten Sie suchen?",
        "job": "💼 Jobs suchen",
        "home": "🏠 Wohnungen suchen",
        "city": "Bitte geben Sie den Namen der Stadt ein:",
        "results": "🔎 Suchergebnisse für <b>{city}</b>",
        "open": "🔗 Suche bei {site}",
        "back": "🔙 Zurück",
        "share": "📤 Bot teilen",
        "language": "🌍 Sprache wählen",
        "done": "Für eine neue Suche gehen Sie zum Hauptmenü.",
        "error": "Ein Fehler ist aufgetreten."
    },
    "en": {
        "welcome": "Hello! 👋\nWelcome to the Job and Housing Bot.\n\nChoose a country:",
        "country": "Choose a country:",
        "type": "What would you like to search for?",
        "job": "💼 Find Jobs",
        "home": "🏠 Find Housing",
        "city": "Enter the city name:",
        "results": "🔎 Search results for <b>{city}</b>",
        "open": "🔗 Search on {site}",
        "back": "🔙 Back",
        "share": "📤 Share Bot",
        "language": "🌍 Select Language",
        "done": "Use the main menu for a new search.",
        "error": "Something went wrong."
    }
}

COUNTRIES = {
    "de": "🇩🇪 Deutschland",
    "ch": "🇨🇭 Schweiz",
    "at": "🇦🇹 Österreich"
}

SITES = {
    "de": {
        "job": [
            ("Arbeitsagentur", "arbeitsagentur.de"),
            ("Indeed", "de.indeed.com"),
            ("StepStone", "stepstone.de")
        ],
        "home": [
            ("ImmobilienScout24", "immobilienscout24.de"),
            ("Immowelt", "immowelt.de"),
            ("Kleinanzeigen", "kleinanzeigen.de")
        ]
    },
    "ch": {
        "job": [
            ("Jobs.ch", "jobs.ch"),
            ("Indeed", "ch.indeed.com"),
            ("JobScout24", "jobscout24.ch")
        ],
        "home": [
            ("Homegate", "homegate.ch"),
            ("ImmoScout24", "immoscout24.ch"),
            ("Comparis", "comparis.ch")
        ]
    },
    "at": {
        "job": [
            ("AMS", "ams.at"),
            ("Karriere.at", "karriere.at"),
            ("Indeed", "at.indeed.com")
        ],
        "home": [
            ("Willhaben", "willhaben.at"),
            ("ImmoScout24", "immobilienscout24.at"),
            ("DerStandard", "immobilien.derstandard.at")
        ]
    }
}

# ================= HELPERS =================

def get_lang(uid):
    return users.get(uid, {}).get("lang", "fa")


def get_text(uid, key):
    return TEXTS[get_lang(uid)][key]


def main_menu(chat_id, uid):
    t = TEXTS[get_lang(uid)]

    markup = InlineKeyboardMarkup(row_width=1)
    markup.add(
        InlineKeyboardButton("🇩🇪 Germany", callback_data="country_de"),
        InlineKeyboardButton("🇨🇭 Switzerland", callback_data="country_ch"),
        InlineKeyboardButton("🇦🇹 Austria", callback_data="country_at"),
        InlineKeyboardButton(t["language"], callback_data="languages")
    )

    bot.send_message(chat_id, t["welcome"], reply_markup=markup)


def show_type(chat_id, uid):
    t = TEXTS[get_lang(uid)]

    markup = InlineKeyboardMarkup(row_width=1)
    markup.add(
        InlineKeyboardButton(t["job"], callback_data="type_job"),
        InlineKeyboardButton(t["home"], callback_data="type_home"),
        InlineKeyboardButton(t["back"], callback_data="main")
    )

    bot.send_message(chat_id, t["type"], reply_markup=markup)


def send_results(chat_id, uid, city):
    data = users.get(uid, {})
    country = data.get("country", "de")
    category = data.get("type", "job")
    t = TEXTS[get_lang(uid)]

    markup = InlineKeyboardMarkup(row_width=1)

    for site, domain in SITES[country][category]:
        search_text = f"site:{domain} {city}"

        if category == "job":
            search_text += " jobs vacancies"
        else:
            search_text += " rent apartment housing"

        url = "https://www.google.com/search?q=" + quote_plus(search_text)

        markup.add(
            InlineKeyboardButton(
                t["open"].format(site=site),
                url=url
            )
        )

    markup.add(
        InlineKeyboardButton(t["back"], callback_data="main")
    )

    bot.send_message(
        chat_id,
        t["results"].format(city=city),
        reply_markup=markup
    )


# ================= START =================

@bot.message_handler(commands=["start"])
def start(message):
    uid = message.from_user.id
    users[uid] = {"lang": "fa"}
    main_menu(message.chat.id, uid)


@bot.message_handler(commands=["help"])
def help_command(message):
    start(message)


# ================= CALLBACKS =================

@bot.callback_query_handler(func=lambda call: True)
def callbacks(call):
    uid = call.from_user.id
    chat_id = call.message.chat.id
    data = call.data

    bot.answer_callback_query(call.id)

    if uid not in users:
        users[uid] = {"lang": "fa"}

    if data == "languages":
        markup = InlineKeyboardMarkup(row_width=1)
        markup.add(
            InlineKeyboardButton("🇮🇷 فارسی", callback_data="lang_fa"),
            InlineKeyboardButton("🇩🇪 Deutsch", callback_data="lang_de"),
            InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
            InlineKeyboardButton("🔙 Back", callback_data="main")
        )
        bot.send_message(chat_id, "Select your language:", reply_markup=markup)

    elif data.startswith("lang_"):
        lang = data.split("_", 1)[1]
        if lang in TEXTS:
            users[uid]["lang"] = lang
        main_menu(chat_id, uid)

    elif data.startswith("country_"):
        country = data.split("_", 1)[1]
        if country in COUNTRIES:
            users[uid]["country"] = country
            show_type(chat_id, uid)

    elif data.startswith("type_"):
        category = data.split("_", 1)[1]
        if category in ("job", "home"):
            users[uid]["type"] = category
            users[uid]["waiting_city"] = True
            bot.send_message(chat_id, get_text(uid, "city"))

    elif data == "main":
        users[uid]["waiting_city"] = False
        main_menu(chat_id, uid)


# ================= CITY INPUT =================

@bot.message_handler(func=lambda message: True, content_types=["text"])
def text_handler(message):
    uid = message.from_user.id
    city = message.text.strip()

    if uid not in users:
        users[uid] = {"lang": "fa"}

    if users[uid].get("waiting_city"):
        users[uid]["waiting_city"] = False

        if not city or len(city) > 80:
            bot.send_message(message.chat.id, get_text(uid, "error"))
            return

        send_results(message.chat.id, uid, city)

    else:
        main_menu(message.chat.id, uid)


# ================= AUTO POSTER =================

def auto_poster():
    if not CHANNEL_ID:
        print("Automatic posting disabled: CHANNEL_ID is not configured.")
        return

    cities = [
        ("de", "Berlin"),
        ("ch", "Zürich"),
        ("at", "Wien"),
        ("de", "München"),
        ("ch", "Basel"),
        ("de", "Frankfurt"),
        ("at", "Graz")
    ]

    index = 0

    while True:
        try:
            country, city = cities[index % len(cities)]
            index += 1

            text = (
                f"📢 Job and Housing Search\n\n"
                f"🌍 Country: {COUNTRIES[country]}\n"
                f"🏙 City: {city}\n\n"
                f"💼 Find jobs and opportunities\n"
                f"🏠 Search for apartments and housing\n\n"
                f"🤖 Start the bot and search now!"
            )

            markup = InlineKeyboardMarkup()
            markup.add(
                InlineKeyboardButton(
                    "🔎 Search Jobs",
                    url="https://www.google.com/search?q=" +
                    quote_plus(f"jobs in {city}")
                )
            )

            markup.add(
                InlineKeyboardButton(
                    "🏠 Search Housing",
                    url="https://www.google.com/search?q=" +
                    quote_plus(f"apartments for rent in {city}")
                )
            )

            bot.send_message(CHANNEL_ID, text, reply_markup=markup)

        except Exception as e:
            print("Auto poster error:", e)

        time.sleep(max(1, AUTO_POST_HOURS) * 3600)


# ================= RUN BOT =================

if __name__ == "__main__":

    if CHANNEL_ID:
        threading.Thread(
            target=auto_poster,
            daemon=True
        ).start()

    print("Bot is running...")
    while True:
        try:
            bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=30)
        except Exception:
            time.sleep(5)
    
