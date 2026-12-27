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

TEXTS = {
    "de": {
        "welcome": "👋 Willkommen beim intelligenten Job-Bot für die Schweiz, Deutschland und Österreich!\n\n🤖 Dieser Bot sammelt rund um die Uhr neue Angebote und sendet sie Ihnen sofort zu.\n\nBitte wählen Sie Ihr Zielland:",
        "ch": "🇨🇭 Schweiz",
        "de": "🇩🇪 Deutschland",
        "at": "🇦🇹 Österreich",
        "vip": "💎 VIP-Abo",
        "change_lang": "🌐 Sprache ändern",
        "selected": "Land ausgewählt:",
        "active": "✅ Automatische Suche für {country} aktiviert.\nAktuelle Angebote werden geladen...",
        "vip_text": "💎 VIP-Mitgliedschaft\n\n✅ Direkter Kontakt zu Arbeitgebern.\n✅ Angebote 15 Minuten früher erhalten.",
        "pay_btn": "⭐️ Mit Telegram Stars zahlen",
        "pay_msg": "Das automatische Zahlungssystem wird bald freigeschaltet.",
        "job_header": "💼 Neues Stellenangebot",
        "title": "📌 Position:",
        "company": "🏢 Firma:",
        "location": "📍 Ort:",
        "link": "🔗 Zum Angebot:"
    },
    "en": {
        "welcome": "👋 Welcome to the Smart Job Bot for Switzerland, Germany, and Austria!\n\n🤖 This bot collects new listings 24/7 and sends them to you instantly.\n\nPlease select your target country:",
        "ch": "🇨🇭 Switzerland",
        "de": "🇩🇪 Germany",
        "at": "🇦🇹 Austria",
        "vip": "💎 VIP Subscription",
        "change_lang": "🌐 Change Language",
        "selected": "Country selected:",
        "active": "✅ Auto-search activated for {country}.\nChecking latest listings...",
        "vip_text": "💎 VIP Subscription\n\n✅ Direct contact links to employers.\n✅ Receive listings 15 minutes earlier.",
        "pay_btn": "⭐️ Pay with Telegram Stars",
        "pay_msg": "Automatic payment gateway is being connected and will be live soon.",
        "job_header": "💼 New Job Opportunity",
        "title": "📌 Title:",
        "company": "🏢 Company:",
        "location": "📍 Location:",
        "link": "🔗 View Listing:"
    },
    "tr": {
        "welcome": "👋 İsviçre, Almanya ve Avusturya Akıllı İş Botuna Hoş Geldiniz!\n\n🤖 Bu bot 7/24 yeni ilanları toplar ve yayınlandığı anda size gönderir.\n\nLütfen hedef ülkenizi seçin:",
        "ch": "🇨🇭 İsviçre",
        "de": "🇩🇪 Almanya",
        "at": "🇦🇹 Avusturya",
        "vip": "💎 VIP Üyelik",
        "change_lang": "🌐 Dili Değiştir",
        "selected": "Ülke seçildi:",
        "active": "✅ {country} için otomatik arama etkinleştirildi.\nSon ilanlar kontrol ediliyor...",
        "vip_text": "💎 VIP Üyelik\n\n✅ İşverenlerle doğrudan iletişim.\n✅ İlanları 15 dakika daha erken alma.",
        "pay_btn": "⭐️ Telegram Stars ile Öde",
        "pay_msg": "Otomatik ödeme sistemi yakında aktif olacaktır.",
        "job_header": "💼 Yeni İş Fırsatı",
        "title": "📌 Pozisyon:",
        "company": "🏢 Şirket:",
        "location": "📍 Konum:",
        "link": "🔗 İlan Bağlantısı:"
    },
    "es": {
        "welcome": "👋 ¡Bienvenido al Bot Inteligente de Empleo para Suiza, Alemania y Austria!\n\n🤖 Este bot recopila nuevas ofertas las 24 horas y te las envía al instante.\n\nPor favor, selecciona tu país de destino:",
        "ch": "🇨🇭 Suiza",
        "de": "🇩🇪 Alemania",
        "at": "🇦🇹 Austria",
        "vip": "💎 Suscripción VIP",
        "change_lang": "🌐 Cambiar idioma",
        "selected": "País seleccionado:",
        "active": "✅ Búsqueda automática activada para {country}.\nCargando últimas ofertas...",
        "vip_text": "💎 Membresía VIP\n\n✅ Enlaces directos con empleadores.\n✅ Recibe las ofertas 15 minutos antes.",
        "pay_btn": "⭐️ Pagar con Telegram Stars",
        "pay_msg": "La pasarela de pago automática se activará muy pronto.",
        "job_header": "💼 Nueva Oferta de Empleo",
        "title": "📌 Puesto:",
        "company": "🏢 Empresa:",
        "location": "📍 Ubicación:",
        "link": "🔗 Ver oferta:"
    },
    "fr": {
        "welcome": "👋 Bienvenue sur le Bot Intelligent d'Emploi pour la Suisse, l'Allemagne et l'Autriche !\n\n🤖 Ce bot collecte les nouvelles annonces 24h/24 et vous les envoie instantanément.\n\nVeuillez sélectionner votre pays cible :",
        "ch": "🇨🇭 Suisse",
        "de": "🇩🇪 Allemagne",
        "at": "🇦🇹 Autriche",
        "vip": "💎 Abonnement VIP",
        "change_lang": "🌐 Changer de langue",
        "selected": "Pays sélectionné :",
        "active": "✅ Recherche automatique activée pour {country}.\nChargement des dernières offres...",
        "vip_text": "💎 Adhésion VIP\n\n✅ Liens directs avec les employeurs.\n✅ Recevez les annonces 15 minutes plus tôt.",
        "pay_btn": "⭐️ Payer avec Telegram Stars",
        "pay_msg": "La passerelle de paiement automatique sera bientôt activée.",
        "job_header": "💼 Nouvelle Offre d'Emploi",
        "title": "📌 Poste :",
        "company": "🏢 Entreprise :",
        "location": "📍 Lieu :",
        "link": "🔗 Voir l'offre :"
    },
    "it": {
        "welcome": "👋 Benvenuto nel Bot Intelligente di Lavoro per Svizzera, Germania e Austria!\n\n🤖 Questo bot raccoglie nuove offerte 24 ore su 24 e te le invia all'istante.\n\nSeleziona il tuo paese di destinazione:",
        "ch": "🇨🇭 Svizzera",
        "de": "🇩🇪 Germania",
        "at": "🇦🇹 Austria",
        "vip": "💎 Abbonamento VIP",
        "change_lang": "🌐 Cambia lingua",
        "selected": "Paese selezionato:",
        "active": "✅ Ricerca automatica attivata per {country}.\nCaricamento ultime offerte...",
        "vip_text": "💎 Iscrizione VIP\n\n✅ Contatto diretto con datori di lavoro.\n✅ Ricevi gli annunci 15 minuti prima.",
        "pay_btn": "⭐️ Paga con Telegram Stars",
        "pay_msg": "Il sistema di pagamento automatico sarà attivo a breve.",
        "job_header": "💼 Nuova Offerta di Lavoro",
        "title": "📌 Posizione:",
        "company": "🏢 Azienda:",
        "location": "📍 Località:",
        "link": "🔗 Vedi offerta:"
    },
    "fa": {
        "welcome": "👋 سلام! به ربات هوشمند کاریابی سوئیس، آلمان و اتریش خوش آمدید.\n\n🤖 این ربات به صورت ۲۴ ساعته آگهی‌های جدید را جمع‌آوری کرده و به محض انتشار برای شما می‌فرستد.\n\nلطفاً کشور مورد نظر خود را انتخاب کنید:",
        "ch": "🇨🇭 سوئیس",
        "de": "🇩🇪 آلمان",
        "at": "🇦🇹 اتریش",
        "vip": "💎 خرید اشتراک VIP",
        "change_lang": "🌐 تغییر زبان",
        "selected": "کشور انتخاب شد:",
        "active": "✅ جستجوی خودکار برای {country} فعال شد.\nدر حال بررسی آخرین آگهی‌ها...",
        "vip_text": "💎 اشتراک ویژه (VIP)\n\n✅ لینک مستقیم تماس با کارفرما.\n✅ دریافت آگهی‌ها ۱۵ دقیقه زودتر از کاربران رایگان.",
        "pay_btn": "⭐️ پرداخت با Telegram Stars",
        "pay_msg": "درگاه پرداخت خودکار در حال اتصال است. به زودی فعال می‌شود.",
        "job_header": "💼 فرصت شغلی جدید",
        "title": "📌 عنوان:",
        "company": "🏢 شرکت:",
        "location": "📍 موقعیت:",
        "link": "🔗 لینک آگهی:"
    }
}

@app.route('/')
def home():
    return "DACH Multilingual Bot is running 24/7!"

def get_language_menu():
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("🇩🇪 Deutsch", callback_data="lang_de"),
        InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
        InlineKeyboardButton("🇹🇷 Türkçe", callback_data="lang_tr"),
        InlineKeyboardButton("🇪🇸 Español", callback_data="lang_es"),
        InlineKeyboardButton("🇫🇷 Français", callback_data="lang_fr"),
        InlineKeyboardButton("🇮🇹 Italiano", callback_data="lang_it"),
        InlineKeyboardButton("🇮🇷 فارسی", callback_data="lang_fa")
    )
    return markup

def get_main_menu(lang="de"):
    t = TEXTS.get(lang, TEXTS["de"])
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton(t["ch"], callback_data="country_CH"),
        InlineKeyboardButton(t["de"], callback_data="country_DE"),
        InlineKeyboardButton(t["at"], callback_data="country_AT"),
        InlineKeyboardButton(t["vip"], callback_data="vip_info"),
        InlineKeyboardButton(t["change_lang"], callback_data="select_lang")
    )
    return markup

@bot.message_handler(commands=['start'])
def send_welcome(message):
    chat_id = message.chat.id
    if chat_id not in users:
        users[chat_id] = {"country": "ALL", "lang": "de", "vip": False}
    
    lang_prompt = (
        "🌐 Bitte wählen Sie Ihre Sprache:\n"
        "🌐 Please select your language:\n"
        "🌐 Lütfen dilinizi seçin:\n"
        "🌐 Selecciona tu idioma:\n"
        "🌐 Choisissez votre langue :\n"
        "🌐 Seleziona la tua lingua:\n"
        "🌐 لطفاً زبان خود را انتخاب کنید:"
    )
    bot.send_message(chat_id, lang_prompt, reply_markup=get_language_menu())

@bot.callback_query_handler(func=lambda call: True)
def handle_query(call):
    chat_id = call.message.chat.id
    if chat_id not in users:
        users[chat_id] = {"country": "ALL", "lang": "de", "vip": False}

    if call.data == "select_lang":
        bot.answer_callback_query(call.id)
        send_welcome(call.message)

    elif call.data.startswith("lang_"):
        lang = call.data.split("_")[1]
        users[chat_id]["lang"] = lang
        t = TEXTS.get(lang, TEXTS["de"])
        bot.answer_callback_query(call.id)
        bot.send_message(chat_id, t["welcome"], reply_markup=get_main_menu(lang))

    elif call.data.startswith("country_"):
        country = call.data.split("_")[1]
        users[chat_id]["country"] = country
        lang = users[chat_id].get("lang", "de")
        t = TEXTS.get(lang, TEXTS["de"])
        
        country_label = t[country.lower()]
        bot.answer_callback_query(call.id, f"{t['selected']} {country_label}")

 bot.send_message(chat_id, t["active"].format(country=country_label))
 
        fetch_and_send_jobs(target_chat_id=chat_id, country_filter=country)

    elif call.data == "vip_info":
        lang = users[chat_id].get("lang", "de")
        t = TEXTS.get(lang, TEXTS["de"])
        bot.answer_callback_query(call.id)
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton(t["pay_btn"], callback_data="pay_stars"))
        bot.send_message(chat_id, t["vip_text"], reply_markup=markup)

    elif call.data == "pay_stars":
        lang = users[chat_id].get("lang", "de")
        t = TEXTS.get(lang, TEXTS["de"])
        bot.answer_callback_query(call.id)
        bot.send_message(chat_id, t["pay_msg"])

def format_job_message(job, lang="de"):
    t = TEXTS.get(lang, TEXTS["de"])
    title = job.get("title")
    company = job.get("company_name")
    location = job.get("location")
    url = job.get("url")
    return (
        f"{t['job_header']}\n\n"
        f"{t['title']} {title}\n"
        f"{t['company']} {company}\n"
        f"{t['location']} {location}\n\n"
        f"{t['link']}\n{url}"
    )

def fetch_and_send_jobs(target_chat_id=None, country_filter="ALL"):
    try:
        response = requests.get("https://arbeitnow.com", timeout=15)
        if response.status_code == 200:
            all_jobs = response.json().get("data", [])
            keywords = {
                "CH": ["switzerland", "schweiz", "zurich", "zürich", "geneva", "basel", "bern"],
                "DE": ["germany", "deutschland", "berlin", "munich", "münchen", "hamburg", "frankfurt", "remote"],
                "AT": ["austria", "österreich", "vienna", "wien", "salzburg", "graz"]
            }
            if target_chat_id:
                lang = users.get(target_chat_id, {}).get("lang", "de")
                filtered_jobs = []
                if country_filter in keywords:
                    for job in all_jobs:
                        loc = (job.get("location") or "").lower()
                        if any(k in loc for k in keywords[country_filter]):
                            filtered_jobs.append(job)
                jobs_to_send = filtered_jobs[:5] if filtered_jobs else all_jobs[:5]
                for job in jobs_to_send:
                    msg = format_job_message(job, lang)
                    bot.send_message(target_chat_id, msg, disable_web_page_preview=True)
            else:
                for job in all_jobs[:10]:
                    job_id = job.get("slug")
                    if job_id not in seen_jobs:
                        seen_jobs.add(job_id)
                        for uid, udata in list(users.items()):
                            try:
                                u_lang = udata.get("lang", "de")
                                msg = format_job_message(job, u_lang)
                                bot.send_message(uid, msg, disable_web_page_preview=True)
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

