import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import requests
import math

BOT_TOKEN = "7318741358:AAFFQX_F8crx2O7RODkktim3QiMURREMEqg"  # 🔹 o'z bot tokeningni yoz
API_KEY = "919215d21536fb2486c1409A9A92ef54"
BASE_URL = "https://api.sms-activate.org/stubs/handler_api.php"

bot = telebot.TeleBot(BOT_TOKEN)

# Har bir sahifada nechta davlat chiqsin
ITEMS_PER_PAGE = 10

# Bayroqcha + nom (qisman qo‘lda yozamiz, qolganlari default)
COUNTRY_NAMES = {
    "0": "🇷🇺 Russia",
    "6": "🇺🇸 USA",
    "22": "🇸🇦 Saudi Arabia",
    "173": "🇵🇰 Pakistan",
    "1": "🇺🇦 Ukraine",
    "13": "🇮🇳 India",
    "62": "🇦🇫 Afghanistan",
    "187": "🇦🇺 Australia",
    "179": "🇨🇬 Congo (Rep.)",
    "174": "🇨🇺 Cuba",
    "12": "🇩🇿 Algeria",
    "11": "🇰🇬 Kyrgyzstan",
    "195": "🇳🇬 Nigeria",
    # istasang to‘liq ro‘yxat qo‘shib chiqish mumkin
}


# 🔹 Davlatlar ro‘yxatini olish
def get_countries():
    url = f"{BASE_URL}?api_key={API_KEY}&action=getPrices&service=tg"
    resp = requests.get(url).json()
    countries = []
    for cid, info in resp.items():
        # Narx olish
        price = list(info.values())[0]["cost"]
        # Nomi + bayroqcha
        name = COUNTRY_NAMES.get(cid, f"Country {cid}")
        countries.append((cid, name, price))
    return countries


# 🔹 Sahifa chiqarish
def generate_page(page, countries):
    markup = InlineKeyboardMarkup(row_width=2)
    start = page * ITEMS_PER_PAGE
    end = start + ITEMS_PER_PAGE
    for cid, name, price in countries[start:end]:
        markup.add(InlineKeyboardButton(f"{name} - {price} so'm", callback_data=f"country_{cid}"))

    # Sahifalar tugmalari
    total_pages = math.ceil(len(countries) / ITEMS_PER_PAGE)
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton("⬅️", callback_data=f"page_{page - 1}"))
    if page < total_pages - 1:
        nav.append(InlineKeyboardButton("➡️", callback_data=f"page_{page + 1}"))
    if nav:
        markup.row(*nav)
    return markup, total_pages


# ➤ /raqam komandasi
@bot.message_handler(commands=["raqam"])
def show_countries(message):
    countries = get_countries()
    markup, total_pages = generate_page(0, countries)
    bot.send_message(message.chat.id, f"🎁 Topilgan davlatlar ro'yxati:\nSahifa 1/{total_pages}", reply_markup=markup)


# ➤ Sahifalarni o‘zgartirish
@bot.callback_query_handler(func=lambda call: call.data.startswith("page_"))
def change_page(call):
    page = int(call.data.split("_")[1])
    countries = get_countries()
    markup, total_pages = generate_page(page, countries)
    bot.edit_message_text(chat_id=call.message.chat.id,
                          message_id=call.message.message_id,
                          text=f"🎁 Topilgan davlatlar ro'yxati:\nSahifa {page + 1}/{total_pages}",
                          reply_markup=markup)


# ➤ Davlat tanlaganda raqam olish
@bot.callback_query_handler(func=lambda call: call.data.startswith("country_"))
def handle_country(call):
    cid = call.data.split("_")[1]
    name = COUNTRY_NAMES.get(cid, f"Country {cid}")

    # API orqali raqam olish
    resp = requests.get(f"{BASE_URL}?api_key={API_KEY}&action=getNumber&service=tg&country={cid}")
    if "ACCESS_NUMBER" in resp.text:
        parts = resp.text.split(":")
        request_id, number = parts[1], parts[2]
        bot.send_message(call.message.chat.id,
                         f"✅ {name} raqami olindi!\n\n📱 Raqam: +{number}\n🆔 Request ID: {request_id}\n\n"
                         f"ℹ️ Kodni olish uchun /sms {request_id} yozing")
    else:
        bot.send_message(call.message.chat.id, f"❌ {name} uchun raqam olishda xatolik.\nAPI javobi: {resp.text}")


# ➤ SMS tekshirish
@bot.message_handler(commands=["sms"])
def sms(message):
    args = message.text.split()
    if len(args) < 2:
        bot.send_message(message.chat.id, "ℹ️ Foydalanish: /sms <request_id>")
        return

    request_id = args[1]
    resp = requests.get(f"{BASE_URL}?api_key={API_KEY}&action=getStatus&id={request_id}").text
    if "STATUS_OK" in resp:
        code = resp.split(":")[1]
        bot.send_message(message.chat.id, f"✅ SMS keldi!\nKod: {code}")
    else:
        bot.send_message(message.chat.id, f"📩 Hali SMS yo‘q.\nAPI javobi: {resp}")


bot.polling()
