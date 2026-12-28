import os, time, threading, urllib.parse, requests, telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, WebApplnfo
from flask import Flask, send_file
from deep_translator import GoogleTranslator
from google import genai
from gtts import gTTS
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = "@dachjobhome2027"
bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)
users = {}

CITIES = {
    "ch": ["Zürich", "Basel", "Bern", "Genève", "Lausanne", "Luzern", "St. Gallen", "Winterthur"],
    "de": ["Berlin", "München", "Hamburg", "Frankfurt", "Köln", "Stuttgart", "Düsseldorf", "Dortmund"],
    "at": ["Wien", "Graz", "Linz", "Salzburg", "Innsbruck", "Klagenfurt"]
}

TEXTS = {
    "fa": {"country": "🌍 کشور مورد نظر را انتخاب کنید:", "ch": "🇨🇭 سوئیس", "de": "🇩🇪 آلمان", "at": "🇦🇹 اتریش", "type": "🔍 دنبال چه چیزی هستید؟", "job": "💼 جستجوی کار", "home": "🏠 جستجوی خانه", "ask_city": "🏙 شهر را انتخاب کنید یا نام هر شهر دیگری را تایپ کنید:", "searching": "⏳ در حال جستجو...", "open_link": "🔗 مشاهده آگهی", "back": "🔙 منوی اصلی", "share": "📤 معرفی ربات به دوستان"},
    "de": {"country": "🌍 Zielland wählen:", "ch": "🇨🇭 Schweiz", "de": "🇩🇪 Deutschland", "at": "🇦🇹 Österreich", "type": "🔍 Wonach suchen Sie?", "job": "💼 Arbeit / Jobs", "home": "🏠 Wohnung", "ask_city": "🏙 Stadt wählen oder Stadtnamen eingeben:", "searching": "⏳ Suche läuft...", "open_link": "🔗 Angebot ansehen", "back": "🔙 Hauptmenü", "share": "📤 Bot teilen"},
    "en": {"country": "🌍 Select target country:", "ch": "🇨🇭 Switzerland", "de": "🇩🇪 Germany", "at": "🇦🇹 Austria", "type": "🔍 What are you looking for?", "job": "💼 Find a Job", "home": "🏠 Find a Home", "ask_city": "🏙 Select a city or type any city name:", "searching": "⏳ Searching...", "open_link": "🔗 View Listing", "back": "🔙 Main Menu", "share": "📤 Share Bot"},
    "ar": {"country": "🌍 اختر الدولة:", "ch": "🇨🇭 سويسرا", "de": "🇩🇪 ألمانيا", "at": "🇦🇹 النمسا", "type": "🔍 عن ماذا تبحث؟", "job": "💼 البحث عن عمل", "home": "🏠 البحث عن سكن", "ask_city": "🏙 اختر مدينة أو اكتب اسم أي مدينة:", "searching": "⏳ جاري البحث...", "open_link": "🔗 عرض الإعلان", "back": "🔙 القائمة الرئيسية", "share": "📤 مشاركة البوت"},
    "tr": {"country": "🌍 Ülke seçin:", "ch": "🇨🇭 İsviçre", "de": "🇩🇪 Almanya", "at": "🇦🇹 Avusturya", "type": "🔍 Ne arıyorsunuz?", "job": "💼 İş İlanları", "home": "🏠 Kiralık Ev", "ask_city": "🏙 Şehir seçin veya adını yazın:", "searching": "⏳ Aranıyor...", "open_link": "🔗 İlanı Gör", "back": "🔙 Ana Menü", "share": "📤 Botu Paylaş"},
    "fr": {"country": "🌍 Choisissez le pays:", "ch": "🇨🇭 Suisse", "de": "🇩🇪 Allemagne", "at": "🇦🇹 Autriche", "type": "🔍 Que recherchez-vous?", "job": "💼 Emploi", "home": "🏠 Logement", "ask_city": "🏙 Choisissez ou tapez une ville:", "searching": "⏳ Recherche...", "open_link": "🔗 Voir l'annonce", "back": "🔙 Menu principal", "share": "📤 Partager"}
}

def get_lang(uid): return users.get(uid, {}).get("lang", "fa")

def tr(text, lang):
    if lang == "fa": return text
    try: return GoogleTranslator(source='fa', target=lang).translate(text)
    except Exception: return text

def tr_job(text, lang):
    if lang == "de": return text
    try: return GoogleTranslator(source='auto', target=lang).translate(text)
    except Exception: return text

def make_link(domain, parts, params=None):
    url = "ht" + "tps://" + domain.split("://")[-1]
    if parts: url += "/" + "/".join(parts)
    if params: url += "?" + urllib.parse.urlencode(params)
    return url

@bot.message_handler(commands=['start'])
def send_welcome(message):
    users[message.from_user.id] = {"lang": "fa"}
    m = InlineKeyboardMarkup(row_width=2)
    m.add(InlineKeyboardButton("🇮🇷 فارسی", callback_data="lang_fa"), InlineKeyboardButton("🇩🇪 Deutsch", callback_data="lang_de"), InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"), InlineKeyboardButton("🇸🇦 العربية", callback_data="lang_ar"), InlineKeyboardButton("🇹🇷 Türkçe", callback_data="lang_tr"), InlineKeyboardButton("🇫🇷 Français", callback_data="lang_fr"))
    bot.send_message(message.chat.id, "👋 لطفاً زبان خود را انتخاب کنید / Select language:", reply_markup=m)

def show_countries(chat_id, uid):
    t = TEXTS[get_lang(uid)]
    m = InlineKeyboardMarkup(row_width=1)
    m.add(InlineKeyboardButton(t["ch"], callback_data="country_ch"), InlineKeyboardButton(t["de"], callback_data="country_de"), InlineKeyboardButton(t["at"], callback_data="country_at"))
    bot.send_message(chat_id, t["country"], reply_markup=m)

def show_cities(chat_id, uid):
    t = TEXTS[get_lang(uid)]
    country = users.get(uid, {}).get("country", "ch")
    m = InlineKeyboardMarkup(row_width=2)
    m.add(*[InlineKeyboardButton(f"📍 {c}", callback_data=f"city_{c}") for c in CITIES.get(country, CITIES["ch"])])
    m.add(InlineKeyboardButton(t["back"], callback_data="main_menu"))
    bot.send_message(chat_id, t["ask_city"], reply_markup=m)

def get_listings(country, stype, city, lang):
    res = []
    slug = city.lower().replace("ü", "ue").replace("ö", "oe").replace("ä", "ae").replace(" ", "-").replace("/", "-")
    if stype == "job":
        try:
            r = requests.get(make_link("https://arbeitnow.com", ["api", "job-board-api"]), timeout=6)
            if r.status_code == 200:
                for j in r.json().get("data", []):
                    if city.lower() in j.get("location", "").lower() and j.get("url"):
                        res.append({"title": f"💼 {tr_job(j.get('title', ''), lang)}\n({j.get('title', '')})", "loc": f"📍 {j.get('location', city)}", "url": j.get("url")})
                    if len(res) >= 3: break
        except Exception: pass
        links = {"ch": [("Jobs.ch", make_link("www.jobs.ch", ["en", "vacancies"], {"location": city})), ("Indeed CH", make_link("https://indeed.com", ["jobs"], {"l": city}))], "de": [("Indeed DE", make_link("https://indeed.com", ["jobs"], {"l": city})), ("StepStone DE", make_link("www.stepstone.de", ["jobs", f"in-{slug}"]))], "at": [("Karriere.at", make_link("www.karriere.at", ["jobs", slug])), ("Indeed AT", make_link("https://indeed.com", ["jobs"], {"l": city}))]}
        for name, u in links.get(country, links["ch"]): res.append({"title": tr(f"تمام آگهی‌های استخدام امروز در {city}", lang), "loc": f"🌐 {name}", "url": u})
    else:
        links = {"ch": [("Homegate.ch", make_link("www.homegate.ch", ["rent", "real-estate", f"city-{slug}", "matching-list"])), ("ImmoScout24.ch", make_link("www.immoscout24.ch", ["en", "real-estate", "rent", f"city-{slug}"]))], "de": [("ImmoScout24.de", make_link("www.immobilienscout24.de", ["Suche", "de", slug, "wohnung-mieten"])), ("WG-Gesucht.de", make_link("www.wg-gesucht.de", [f"wohnungen-in-{slug}.0.2.1.0.html"]))], "at": [("Willhaben.at", make_link("www.willhaben.at", ["iad", "immobilien", "mietwohnungen", "mietwohnung-angebote"], {"keyword": city})), ("ImmoScout24.at", make_link("www.immobilienscout24.at", ["regional", slug, "wohnung-mieten"]))]}
        for name, u in links.get(country, links["ch"]): res.append({"title": tr(f"لیست خانه‌های اجاره‌ای جدید در {city}", lang), "loc": f"🏠 {name}", "url": u})
    return res

def send_results(chat_id, uid, city):
    lang = get_lang(uid)
    t = TEXTS[lang]
    bot.send_message(chat_id, t["searching"])
    for item in get_listings(users.get(uid, {}).get("country", "ch"), users.get(uid, {}).get("type", "job"), city, lang):
        try:
            m = InlineKeyboardMarkup()
            m.add(InlineKeyboardButton(t["open_link"], url=item["url"]))
            bot.send_message(chat_id, f"{item['title']}\n{item['loc']}", reply_markup=m)
        except Exception: pass
    nav = InlineKeyboardMarkup(row_width=1)
    try:
        un = bot.get_me().username
        nav.add(InlineKeyboardButton(t["share"], url=make_link("t.me", ["share", "url"], {"url": make_link("t.me", [un])})))
    except Exception: pass
    nav.add(InlineKeyboardButton(t["back"], callback_data="main_menu"))
    bot.send_message(chat_id, "✅", reply_markup=nav)

@bot.callback_query_handler(func=lambda call: True)
def callbacks(call):
    uid, cid, d = call.from_user.id, call.message.chat.id, call.data
    bot.answer_callback_query(call.id)
    if d.startswith("lang_"):
        users[uid] = {"lang": d.split("_")[1]}
        show_countries(cid, uid)
    elif d.startswith("country_"):
        users.setdefault(uid, {})["country"] = d.split("_")[1]
        t = TEXTS[get_lang(uid)]
        m = InlineKeyboardMarkup(row_width=1)
        m.add(InlineKeyboardButton(t["job"], callback_data="type_job"), InlineKeyboardButton(t["home"], callback_data="type_home"), InlineKeyboardButton(t["back"], callback_data="main_menu"))
        bot.send_message(cid, t["type"], reply_markup=m)
    elif d.startswith("type_"):
        users.setdefault(uid, {})["type"] = d.split("_")[1]
        users[uid]["wait"] = True
        show_cities(cid, uid)
    elif d.startswith("city_"):
        users.setdefault(uid, {})["wait"] = False
        send_results(cid, uid, d.split("_", 1)[1])
    elif d == "main_menu": show_countries(cid, uid)

@bot.message_handler(func=lambda message: True)
def text_msg(message):
    uid = message.from_user.id
    if users.get(uid, {}).get("wait"):
        users[uid]["wait"] = False
        send_results(message.chat.id, uid, message.text.strip())
    else: send_welcome(message)

def auto_poster():
    time.sleep(15)
    cycle = [("de", "Berlin"), ("ch", "Zürich"), ("at", "Wien"), ("de", "München"), ("ch", "Basel"), ("de", "Frankfurt")]
    idx = 0
    while True:
        try:
            country, city = cycle[idx % len(cycle)]
            idx += 1
            un = bot.get_me().username
            items = get_listings(country, "job", city, "fa")
            if items:
                txt = f"📢 Stellenangebote & Jobs in {city}\n💼 جدیدترین آگهی‌های استخدام امروز در شهر {city}\n\n🔍 جستجوی رایگان کار و خانه در تمام شهرهای آلمان 🇩🇪، سوئیس 🇨🇭 و اتریش 🇦🇹:\n🤖 @{un}"
                m = InlineKeyboardMarkup(row_width=1)

                m.add(InlineKeyboardButton(f"🔗 مشاهده آگهی‌های {city}", url=items[0]["url"]), InlineKeyboardButton("🤖 ورود به ربات جستجوی رایگان", url=make_link("t.me", [un])))
                bot.send_message(CHANNEL_ID, txt, reply_markup=m)
        except Exception as e:
            print("Channel error:", e)
        time.sleep(10800)

@app.route('/')
def home():
    return "Bot is alive!"
    # --- شروع کدهای معلم زنده زبان ---
ai_client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# حتما لینک سرور خودتان (مثلا لینک Render) را جایگزین لینک زیر کنید
WEBAPP_URL = os.environ.get("RENDER_EXTERNAL_URL", "") + "/learn


@app.route('/learn')
def cartoon_teacher_page():
    return send_file('learn.html')

@bot.callback_query_handler(func=lambda call: call.data == "menu_learn")
def open_cartoon_teacher(call):
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("🎬 شروع کلاس زنده با کارتونک", web_app=WebAppInfo(url=WEBAPP_URL)))
    markup.add(InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu"))
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text="🎓 روی دکمه زیر بزنید یا هر سوالی دارید با دستور `/dars` بپرسید:",
        parse_mode="Markdown",
        reply_markup=markup
    )

@bot.message_handler(commands=['dars', 'ask', 'learn'])
def smart_teacher_command(message):
    user_query = message.text.split(maxsplit=1)
    if len(user_query) < 2:
        bot.reply_to(message, "📚 سوال یا جمله خود را بعد از `/dars` بنویسید.\nمثال:\n`/dars چطور در رستوران غذا سفارش بدهم؟`", parse_mode="Markdown")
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
        if message.chat.type == "private":
            markup.add(InlineKeyboardButton("🎬 تدریس زنده با کارتونک", web_app=WebAppInfo(url=live_cartoon_url)))
        else:
            bot_username = bot.get_me().username
            markup.add(InlineKeyboardButton("🎬 تدریس زنده با کارتونک", url=f"https://t.me{bot_username}?start=cartoon"))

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
# --- پایان کدهای معلم زنده زبان ---



if __name__ == "__main__":
    threading.Thread(target=lambda: app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))).start()
    threading.Thread(target=auto_poster, daemon=True).start()
    bot.infinity_polling()

