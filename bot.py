import os, time, threading, requests, telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from flask import Flask

bot = telebot.TeleBot(os.environ.get("BOT_TOKEN"))
app = Flask(__name__)
users, seen_jobs = {}, set()

TEXTS = {
    "de": {"w": "👋 Willkommen! Bitte wählen Sie Ihr Zielland:", "ch": "🇨🇭 Schweiz", "de": "🇩🇪 Deutschland", "at": "🇦🇹 Österreich", "vip": "💎 VIP-Abo", "cl": "🌐 Sprache", "sel": "Ausgewählt:", "act": "✅ Suche für {c} aktiv. Lade Angebote...", "vt": "💎 VIP:\n✅ Direkter Kontakt\n✅ 15 Min. früher", "pb": "⭐️ Mit Telegram Stars zahlen", "pm": "Zahlungssystem bald aktiv.", "jh": "💼 Neues Angebot", "t": "📌 Position:", "co": "🏢 Firma:", "lo": "📍 Ort:", "lk": "🔗 Link:"},
    "en": {"w": "👋 Welcome! Please select your target country:", "ch": "🇨🇭 Switzerland", "de": "🇩🇪 Germany", "at": "🇦🇹 Austria", "vip": "💎 VIP", "cl": "🌐 Language", "sel": "Selected:", "act": "✅ Search active for {c}. Loading...", "vt": "💎 VIP:\n✅ Direct contact\n✅ 15 min earlier", "pb": "⭐️ Pay with Telegram Stars", "pm": "Payment coming soon.", "jh": "💼 New Job", "t": "📌 Title:", "co": "🏢 Company:", "lo": "📍 Location:", "lk": "🔗 Link:"},
    "tr": {"w": "👋 Hoş Geldiniz! Lütfen ülkenizi seçin:", "ch": "🇨🇭 İsviçre", "de": "🇩🇪 Almanya", "at": "🇦🇹 Avusturya", "vip": "💎 VIP", "cl": "🌐 Dil", "sel": "Seçildi:", "act": "✅ {c} araması aktif. Yükleniyor...", "vt": "💎 VIP:\n✅ Doğrudan iletişim\n✅ 15 dk erken", "pb": "⭐️ Telegram Stars ile Öde", "pm": "Ödeme yakında aktif.", "jh": "💼 Yeni İş", "t": "📌 Pozisyon:", "co": "🏢 Şirket:", "lo": "📍 Konum:", "lk": "🔗 Bağlantı:"},
    "es": {"w": "👋 ¡Bienvenido! Selecciona tu país:", "ch": "🇨🇭 Suiza", "de": "🇩🇪 Alemania", "at": "🇦🇹 Austria", "vip": "💎 VIP", "cl": "🌐 Idioma", "sel": "Seleccionado:", "act": "✅ Búsqueda activa para {c}. Cargando...", "vt": "💎 VIP:\n✅ Contacto directo\n✅ 15 min antes", "pb": "⭐️ Pagar con Telegram Stars", "pm": "Pago pronto disponible.", "jh": "💼 Nueva Oferta", "t": "📌 Puesto:", "co": "🏢 Empresa:", "lo": "📍 Ubicación:", "lk": "🔗 Enlace:"},
    "fr": {"w": "👋 Bienvenue ! Choisissez votre pays :", "ch": "🇨🇭 Suisse", "de": "🇩🇪 Allemagne", "at": "🇦🇹 Autriche", "vip": "💎 VIP", "cl": "🌐 Langue", "sel": "Sélectionné :", "act": "✅ Recherche active pour {c}. Chargement...", "vt": "💎 VIP :\n✅ Contact direct\n✅ 15 min plus tôt", "pb": "⭐️ Payer avec Telegram Stars", "pm": "Paiement bientôt disponible.", "jh": "💼 Nouvelle Offre", "t": "📌 Poste :", "co": "🏢 Entreprise :", "lo": "📍 Lieu :", "lk": "🔗 Lien :"},
    "it": {"w": "👋 Benvenuto! Seleziona il paese:", "ch": "🇨🇭 Svizzera", "de": "🇩🇪 Germania", "at": "🇦🇹 Austria", "vip": "💎 VIP", "cl": "🌐 Lingua", "sel": "Selezionato:", "act": "✅ Ricerca attiva per {c}. Caricamento...", "vt": "💎 VIP:\n✅ Contatto diretto\n✅ 15 min prima", "pb": "⭐️ Paga con Telegram Stars", "pm": "Pagamento attivo a breve.", "jh": "💼 Nuova Offerta", "t": "📌 Posizione:", "co": "🏢 Azienda:", "lo": "📍 Località:", "lk": "🔗 Link:"},
    "fa": {"w": "👋 خوش آمدید! لطفاً کشور مورد نظر را انتخاب کنید:", "ch": "🇨🇭 سوئیس", "de": "🇩🇪 آلمان", "at": "🇦🇹 اتریش", "vip": "💎 اشتراک VIP", "cl": "🌐 تغییر زبان", "sel": "انتخاب شد:", "act": "✅ جستجو برای {c} فعال شد. در حال بارگذاری...", "vt": "💎 اشتراک VIP:\n✅ لینک مستقیم کارفرما\n✅ ۱۵ دقیقه زودتر", "pb": "⭐️ پرداخت با Telegram Stars", "pm": "درگاه پرداخت به زودی فعال می‌شود.", "jh": "💼 فرصت شغلی جدید", "t": "📌 عنوان:", "co": "🏢 شرکت:", "lo": "📍 موقعیت:", "lk": "🔗 لینک:"}
}

@app.route('/')
def home():
    return "Bot is running 24/7!"

def lang_menu():
    m = InlineKeyboardMarkup(row_width=2)
    m.add(
        InlineKeyboardButton("🇩🇪 Deutsch", callback_data="lang_de"),
        InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
        InlineKeyboardButton("🇹🇷 Türkçe", callback_data="lang_tr"),
        InlineKeyboardButton("🇪🇸 Español", callback_data="lang_es"),
        InlineKeyboardButton("🇫🇷 Français", callback_data="lang_fr"),
        InlineKeyboardButton("🇮🇹 Italiano", callback_data="lang_it"),
        InlineKeyboardButton("🇮🇷 فارسی", callback_data="lang_fa")
    )
    return m

def main_menu(lang="de"):
    t = TEXTS.get(lang, TEXTS["de"])
    m = InlineKeyboardMarkup(row_width=2)
    m.add(
        InlineKeyboardButton(t["ch"], callback_data="country_CH"),
        InlineKeyboardButton(t["de"], callback_data="country_DE"),
        InlineKeyboardButton(t["at"], callback_data="country_AT"),
        InlineKeyboardButton(t["vip"], callback_data="vip_info"),
        InlineKeyboardButton(t["cl"], callback_data="select_lang")
    )
    return m

@bot.message_handler(commands=['start'])
def start(msg):
    cid = msg.chat.id
    users.setdefault(cid, {"country": "ALL", "lang": "de"})
    bot.send_message(cid, "🌐 Select Language / زبان را انتخاب کنید:", reply_markup=lang_menu())

@bot.callback_query_handler(func=lambda c: True)
def query(c):
    cid = c.message.chat.id
    users.setdefault(cid, {"country": "ALL", "lang": "de"})
    if c.data == "select_lang":
        bot.answer_callback_query(c.id)
        start(c.message)
    elif c.data.startswith("lang_"):
        lang = c.data.split("_")[1]
        users[cid]["lang"] = lang
        bot.answer_callback_query(c.id)
        bot.send_message(cid, TEXTS[lang]["w"], reply_markup=main_menu(lang))
    elif c.data.startswith("country_"):
        cnt = c.data.split("_")[1]
        users[cid]["country"] = cnt
        t = TEXTS[users[cid]["lang"]]
        lbl = t[cnt.lower()]
        bot.answer_callback_query(c.id, f"{t['sel']} {lbl}")
        bot.send_message(cid, t["act"].format(c=lbl))
        fetch_jobs(cid, cnt)
    elif c.data == "vip_info":
        t = TEXTS[users[cid]["lang"]]
        bot.answer_callback_query(c.id)
        m = InlineKeyboardMarkup().add(InlineKeyboardButton(t["pb"], callback_data="pay_stars"))
        bot.send_message(cid, t["vt"], reply_markup=m)
    elif c.data == "pay_stars":
        t = TEXTS[users[cid]["lang"]]
        bot.answer_callback_query(c.id)
        bot.send_message(cid, t["pm"])

def fmt(job, lang="de"):
    t = TEXTS.get(lang, TEXTS["de"])
    return f"{t['jh']}\n\n{t['t']} {job.get('title')}\n{t['co']} {job.get('company_name')}\n{t['lo']} {job.get('location')}\n\n{t['lk']}\n{job.get('url')}"

def fetch_jobs(cid=None, cnt="ALL"):
    try:
        r = requests.get("https://arbeitnow.com", timeout=15)
        if r.status_code == 200:
            jobs = r.json().get("data", [])
            kw = {"CH": ["switzerland", "schweiz", "zurich", "zürich", "geneva", "basel", "bern"], "DE": ["germany", "deutschland", "berlin", "munich", "münchen", "hamburg", "frankfurt", "remote"], "AT": ["austria", "österreich", "vienna", "wien", "salzburg", "graz"]}
            if cid:
                lang = users.get(cid, {}).get("lang", "de")
                flt = [j for j in jobs if any(k in (j.get("location") or "").lower() for k in kw.get(cnt, []))]
                for j in (flt[:5] if flt else jobs[:5]):
                    bot.send_message(cid, fmt(j, lang), disable_web_page_preview=True)
            else:
                for j in jobs[:10]:
                    jid = j.get("slug")
                    if jid not in seen_jobs:
                        seen_jobs.add(jid)
                        for u, d in list(users.items()):
                            try:
                                bot.send_message(u, fmt(j, d.get("lang", "de")), disable_web_page_preview=True)
                            except Exception:
                                pass
    except Exception as e:
        print("Error:", e)

def scanner():
    while True:
        fetch_jobs()
        time.sleep(900)

if __name__ == "__main__":
    threading.Thread(target=scanner, daemon=True).start()
    threading.Thread(target=bot.infinity_polling, daemon=True).start()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
