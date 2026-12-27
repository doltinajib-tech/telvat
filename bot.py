import os
import time
import threading
import requests
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from flask import Flask

TOKEN = os.environ.get("BOT_TOKEN")
bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

users = {}
seen_jobs = set()

@app.route('/')
def home():
    return "DACH Bot is running 24/7!"

def get_main_menu():
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("🇨🇭 کار و خانه سوئیس", callback_data="country_CH"),
        InlineKeyboardButton("🇩🇪 کار و خانه آلمان", callback_data="country_DE"),
        InlineKeyboardButton("🇦🇹 کار و خانه اتریش", callback_data="country_AT"),
        InlineKeyboardButton("💎 خرید اشتراک VIP", callback_data="vip_info")
    )
    return markup

@bot.message_handler(commands=['start'])
def send_welcome(message):
    chat_id = message.chat.id
    if chat_id not in users:
        users[chat_id] = {"country": "ALL", "vip": False}
    
    welcome_text = (
        "👋 سلام! به ربات هوشمند کاریابی و مسکن **سوئیس، آلمان و اتریش** خوش آمدید.\n\n"
        "🤖 این ربات به صورت ۲۴ ساعته آگهی‌های جدید را از منابع معتبر اروپایی جمع‌آوری کرده و به محض انتشار برای شما می‌فرستد.\n\n"
        "لطفاً کشور مورد نظر خود را انتخاب کنید:"
    )
    bot.send_message(chat_id, welcome_text, parse_mode="Markdown", reply_markup=get_main_menu())

@bot.callback_query_handler(func=lambda call: True)
def handle_query(call):
    chat_id = call.message.chat.id
    if chat_id not in users:
        users[chat_id] = {"country": "ALL", "vip": False}

    if call.data.startswith("country_"):
        country = call.data.split("_")[1]
        users[chat_id]["country"] = country
        country_names = {"CH": "سوئیس 🇨🇭", "DE": "آلمان 🇩🇪", "AT": "اتریش 🇦🇹"}
        bot.answer_callback_query(call.id, f"کشور {country_names[country]} انتخاب شد!")
        bot.send_message(
            chat_id,
            f"✅ جستجوی خودکار برای **{country_names[country]}** فعال شد.\n"
            "به محض پیدا شدن آگهی جدید، برایتان ارسال می‌شود. در حال بررسی آخرین آگهی‌ها...",
            parse_mode="Markdown"
        )
        fetch_and_send_jobs(target_chat_id=chat_id)

    elif call.data == "vip_info":
        bot.answer_callback_query(call.id)
        vip_text = (
            "💎 **اشتراک ویژه (VIP)**\n\n"
            "با فعال‌سازی اشتراک VIP:\n"
            "✅ لینک مستقیم تماس با کارفرما و صاحب‌خانه برایتان باز می‌شود.\n"
            "✅ آگهی‌ها ۱۵ دقیقه زودتر از کاربران رایگان برایتان ارسال می‌شوند.\n\n"
            "برای فعال‌سازی سریع اشتراک، از طریق دکمه زیر اقدام کنید:"
        )
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("⭐️ پرداخت با Telegram Stars", callback_data="pay_stars"))
        bot.send_message(chat_id, vip_text, parse_mode="Markdown", reply_markup=markup)

    elif call.data == "pay_stars":
        bot.answer_callback_query(call.id)
        bot.send_message(chat_id, "درگاه پرداخت خودکار در حال اتصال است. به زودی فعال می‌شود.")

def fetch_and_send_jobs(target_chat_id=None):
    try:
        response = requests.get("https://arbeitnow.com", timeout=10)
        if response.status_code == 200:
            jobs = response.json().get("data", [])[:5]
            for job in jobs:
                job_id = job.get("slug")
                title = job.get("title")
                company = job.get("company_name")
                location = job.get("location")
                url = job.get("url")

                msg = (
                    f"💼 **فرصت شغلی جدید**\n\n"
                    f"📌 **عنوان:** {title}\n"
                    f"🏢 **شرکت:** {company}\n"
                    f"📍 **موقعیت:** {location}\n\n"
                    f"🔗 [مشاهده آگهی و ارسال رزومه]({url})"
                )

                if target_chat_id:
                    bot.send_message(target_chat_id, msg, parse_mode="Markdown", disable_web_page_preview=True)
                elif job_id not in seen_jobs:
                    seen_jobs.add(job_id)
                    for uid in list(users.keys()):
                        try:
                            bot.send_message(uid, msg, parse_mode="Markdown", disable_web_page_preview=True)
                        except Exception:
                            pass
    except Exception as e:
        print("Error fetching jobs:", e)

def auto_scanner():
    while True:
        fetch_and_send_jobs()
        time.sleep(900)

if __name__ == "__main__":
    threading.Thread(target=auto_scanner, daemon=True).start()
    threading.Thread(target=bot.infinity_polling, daemon=True).start()
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port)

