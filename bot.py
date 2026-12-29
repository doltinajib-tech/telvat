import os
import urllib.parse
import threading
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from flask import Flask, send_file
from google import genai
from gtts import gTTS

BOT_TOKEN = os.environ.get("BOT_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
WEBAPP_URL = os.environ.get("RENDER_EXTERNAL_URL", "") + "/learn"

bot = telebot.TeleBot(BOT_TOKEN)
ai_client = genai.Client(api_key=GEMINI_API_KEY)
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is alive!"

@app.route('/learn')
def cartoon_teacher_page():
    return send_file('learn.html')

def main_menu_keyboard():
    markup = InlineKeyboardMarkup(row_width=1)
    markup.add(
        InlineKeyboardButton("🎬 معلم زنده زبان (کارتونک)", web_app={"url": WEBAPP_URL}),
        InlineKeyboardButton("📚 راهنمای پرسش از معلم هوشمند", callback_data="help_dars")
    )
    return markup

@bot.message_handler(commands=['start', 'menu'])
def send_welcome(message):
    welcome_text = (
        "👋 **سلام! به ربات آموزشی خوش آمدید.**\n\n"
        "🎓 می‌توانید وارد کلاس زنده کارتونک شوید یا با دستور `/dars` هر سوالی درباره زبان آلمانی و انگلیسی دارید بپرسید."
    )
    bot.send_message(message.chat.id, welcome_text, parse_mode="Markdown", reply_markup=main_menu_keyboard())

@bot.callback_query_handler(func=lambda call: call.data == "help_dars")
def help_dars_callback(call):
    text = (
        "📖 **راهنمای معلم هوشمند:**\n\n"
        "کافی است دستور `/dars` را بنویسید و بعد از آن سوال یا جمله فارسی خود را بفرستید.\n"
        "مثال:\n"
        "`/dars چطور در رستوران به آلمانی غذا سفارش بدهم؟`"
    )
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, text, parse_mode="Markdown")

@bot.message_handler(commands=['dars', 'ask', 'learn'])
def smart_teacher_command(message):
    user_query = message.text.split(maxsplit=1)
    if len(user_query) < 2:
        bot.reply_to(message, "📚 سوال خود را بعد از `/dars` بنویسید.\nمثال:\n`/dars چطور به آلمانی بگویم من دنبال کار هستم؟`", parse_mode="Markdown")
        return

    question = user_query[1]
    wait_msg = bot.reply_to(message, "🎓 معلم زبان در حال آماده کردن درس شماست...")

    try:
        prompt = f"""
        تو یک معلم حرفه‌ای زبان آلمانی و انگلیسی هستی. کاربر این سوال یا درخواست آموزشی را دارد: "{question}"
        فقط در ۳ خط کوتاه پاسخ بده:
        خط اول: جمله یا مثال اصلی به زبان آلمانی (فقط متن آلمانی بدون کلمه اضافی)
        خط دوم: ترجمه دقیق همان جمله به زبان انگلیسی (فقط متن انگلیسی بدون کلمه اضافی)
        خط سوم: توضیح کوتاه به فارسی
        """
        response = ai_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        lines = [line.strip() for line in response.text.strip().split('\n') if line.strip()]
        
        german_sentence = lines[0].replace("خط اول:", "").replace("آلمانی:", "").strip()
        english_sentence = lines[1].replace("خط دوم:", "").replace("انگلیسی:", "").strip()
        persian_note = lines[2].replace("خط سوم:", "").strip() if len(lines) > 2 else ""

        tts = gTTS(text=german_sentence, lang="de")
        voice_file = f"teach_{message.chat.id}_{message.message_id}.mp3"
        tts.save(voice_file)

        encoded_de = urllib.parse.quote(german_sentence)
        encoded_en = urllib.parse.quote(english_sentence)
        live_cartoon_url = f"{WEBAPP_URL}?de={encoded_de}&en={encoded_en}"

        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("🎬 تدریس زنده با کارتونک", web_app={"url": live_cartoon_url}))

        reply_text = (
            f"🇩🇪 **Deutsch:** `{german_sentence}`\n"
            f"🇬🇧 **English:** `{english_sentence}`\n\n"
            f"📖 **توضیح معلم:** {persian_note}"
        )

        with open(voice_file, "rb") as voice:
            bot.send_voice(message.chat.id, voice, caption=reply_text, parse_mode="Markdown", reply_to_message_id=message.message_id, reply_markup=markup)

        os.remove(voice_file)
        bot.delete_message(message.chat.id, wait_msg.message_id)

    except Exception as e:
        bot.edit_message_text(f"❌ خطا در ارتباط با معلم زبان: {e}", message.chat.id, wait_msg.message_id)

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

if __name__ == "__main__":
    threading.Thread(target=run_flask).start()
    bot.infinity_polling(skip_pending=True)

