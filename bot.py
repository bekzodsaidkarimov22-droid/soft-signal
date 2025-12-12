import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton, InputMediaPhoto
import random
import sqlite3
from collections import defaultdict
from telebot import TeleBot, types, apihelper

# === SHU QATORNI QO‘SH ===
apihelper.ENABLE_MIDDLEWARE = True
# ==== CONFIG ====
BOT_TOKEN = "8197561600:AAFnViepPvf_mEsZ6fgM04IWfk2Vk6bkNyw"
ADMIN_ID = 7584639843
CHANNEL_USERNAME = "@SOFT_BET1"
BLOCKED_USER_ID = 7990679840

bot = telebot.TeleBot(BOT_TOKEN)

# ==== DATABASE FUNCTION ====
def db_execute(query, params=()):
    conn = sqlite3.connect("soft.db")
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            first_name TEXT,
            username TEXT
        )
    """)
    cur.execute(query, params)
    conn.commit()
    conn.close()

def db_fetchall(query, params=()):
    conn = sqlite3.connect("soft.db")
    cur = conn.cursor()
    cur.execute(query, params)
    data = cur.fetchall()
    conn.close()
    return data

# ==== MEDIA ====
kantora_images = {
    "1xbet": ["xbet1.jpg", "xbet2.jpg"],
    "Linebet": ["linebet1.jpg", "linebet2.jpg"],
    "Winwin": ["winwin1.jpg", "winwin2.jpg"],
    "Dbbet": ["dbbet1.jpg", "dbbet2.jpg"]
}

kantora_links = {
    "1xbet": "https://t.me/SOFT_BONUS/19",
    "Linebet": "https://t.me/SOFT_BONUS/7",
    "Winwin": "https://t.me/SOFT_BONUS/15",
    "Dbbet": "https://t.me/SOFT_BONUS/13"
}


# ==== BLOK TEKSHIRISH HAR BIR XABAR UCHUN ====
@bot.middleware_handler(update_types=['message', 'callback_query'])
def block_check(bot_instance, update):
    user = update.from_user if hasattr(update, 'from_user') else None
    if user and user.id == BLOCKED_USER_ID:
        try:
            bot.send_message(user.id, "🚫 Siz botdan foydalana olmaysiz (bloklangansiz).")
        except:
            pass
        raise telebot.apihelper.ApiTelegramException("Bloklangan foydalanuvchi")


signal_images = ["rasm1.jpg", "rasm2.jpg", "rasm3.jpg", "rasm4.jpg", "rasm5.jpg"]

user_choices = {}
waiting_for_photos = set()
user_photos = defaultdict(list)
broadcast_mode = {}

# ==== START ====
@bot.message_handler(commands=['start'])
def start_message(message):
    if message.from_user.id == BLOCKED_USER_ID:
        return bot.send_message(message.chat.id, "🚫 Siz botdan foydalana olmaysiz (bloklangansiz).")

    user_id = message.from_user.id
    first_name = message.from_user.first_name
    username = message.from_user.username

    db_execute("INSERT OR IGNORE INTO users (user_id, first_name, username) VALUES (?, ?, ?)", (user_id, first_name, username))

    try:
        status = bot.get_chat_member(CHANNEL_USERNAME, user_id).status
        if status in ["member", "administrator", "creator"]:
            show_kantora_menu(message.chat.id)
        else:
            markup = InlineKeyboardMarkup()
            markup.add(InlineKeyboardButton("📢 Kanal", url=f"https://t.me/{CHANNEL_USERNAME.strip('@')}"))
            markup.add(InlineKeyboardButton("✅ Obunani tasdiqlash", callback_data="check_sub"))
            bot.send_message(message.chat.id,
                             "🚫 *Kanalimizga obuna bo‘ling!* \n\nObuna bo‘lgach '✅ Obunani tasdiqlash' tugmasini bosing.",
                             reply_markup=markup, parse_mode="Markdown")
    except:
        bot.send_message(message.chat.id, "❌ Kanal topilmadi yoki yopiq!")

# ==== KANTORA MENU ====
def show_kantora_menu(chat_id):
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("🔵 1XBET", callback_data="kantora_1xbet"),
        InlineKeyboardButton("🟢 LINEBET", callback_data="kantora_Linebet")
    )
    markup.row(
        InlineKeyboardButton("🟣 WINWIN", callback_data="kantora_Winwin"),
        InlineKeyboardButton("🔴 DBBET", callback_data="kantora_Dbbet")
    )
    bot.send_message(chat_id, "✅ Obuna tasdiqlandi!\n\nQuyidagi kantoradan birini tanlang:", reply_markup=markup)

# ==== OBUNA TEKSHIRISH ====
@bot.callback_query_handler(func=lambda call: call.data == "check_sub")
def check_subscription(call):
    try:
        status = bot.get_chat_member(CHANNEL_USERNAME, call.from_user.id).status
        if status in ["member", "administrator", "creator"]:
            bot.delete_message(call.message.chat.id, call.message.message_id)
            show_kantora_menu(call.message.chat.id)
        else:
            bot.answer_callback_query(call.id, "❌ Avval kanalga obuna bo‘ling!", show_alert=True)
    except:
        bot.answer_callback_query(call.id, "❌ Kanal topilmadi yoki yopiq!", show_alert=True)

# ==== KANTORA TANLASH ====
@bot.callback_query_handler(func=lambda call: call.data.startswith("kantora_"))
def send_kantora(call):
    kantora = call.data.split("_")[1]
    user_choices[call.from_user.id] = kantora
    imgs = kantora_images[kantora]

    promo_codes = {
        "1xbet": "SFOT",
        "Linebet": "SOFT",
        "Winwin": "SOFT",
        "Dbbet": "SOFT"
    }
    promo = promo_codes.get(kantora, "SOFT")

    caption = (
        f"✨ <b>{kantora}</b> — 'Apple Of Fortune' uchun signal olish yo‘riqnoma:\n\n"
        "━━━━━━━━━━━━━━━━━━━\n"
        f"🥇 <b>1.</b> Quyidagi <b>havola</b> orqali ro‘yxatdan o‘ting.\n"
        f"🎁 <b>2.</b> PROMOKOD: <code>{promo}</code> — ni kiriting.\n"
        "💰 <b>3.</b> Minimal depozit: <b>10 000 so‘m.</b>\n"
        "━━━━━━━━━━━━━━━━━━━\n\n"
        "📸 So‘ng 2 ta rasm yuboring (ro‘yxat va promokod ko‘rinadigan)."
    )

    media = [
        InputMediaPhoto(open(imgs[0], "rb"), caption=caption, parse_mode="HTML"),
        InputMediaPhoto(open(imgs[1], "rb"))
    ]
    bot.send_media_group(call.message.chat.id, media)

    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("🔗 Ro‘yxatdan o‘tish", url=kantora_links[kantora]))
    bot.send_message(call.message.chat.id, "👇 Quyidagi havola orqali o‘ting:", reply_markup=markup)
    waiting_for_photos.add(call.from_user.id)

# ==== RASM QABUL QILISH ====
@bot.message_handler(content_types=['photo'])
def handle_photos(message):
    if message.from_user.id in waiting_for_photos:
        kantora = user_choices.get(message.from_user.id, "Noma'lum")
        user_photos[message.from_user.id].append(message.photo[-1].file_id)

        if len(user_photos[message.from_user.id]) == 2:
            bot.send_message(message.chat.id,
                             "✅ Rasm qabul qilindi!\n⏳ Tekshiruv 5 daqiqadan 24 soatgacha davom etadi.\n\n"
                             "❗️ Botni bloklamang, aks holda signal ololmaysiz!")

            caption = (
                f"📩 Yangi foydalanuvchi rasm yubordi!\n\n"
                f"👤 User: @{message.from_user.username}\n"
                f"🆔 ID: {message.from_user.id}\n"
                f"🏢 Kantora: {kantora}"
            )

            media = [
                InputMediaPhoto(user_photos[message.from_user.id][0]),
                InputMediaPhoto(user_photos[message.from_user.id][1], caption=caption)
            ]

            bot.send_media_group(ADMIN_ID, media)
            markup = InlineKeyboardMarkup()
            markup.row(
                InlineKeyboardButton("✅ Tasdiqlash", callback_data=f"approve_{message.from_user.id}"),
                InlineKeyboardButton("❌ Bekor qilish", callback_data=f"cancel_{message.from_user.id}")
            )
            bot.send_message(ADMIN_ID, "👇 Amaliyotni tanlang:", reply_markup=markup)
            user_photos[message.from_user.id].clear()

# ==== ADMIN TASDIQLASH / BEKOR ====
@bot.callback_query_handler(func=lambda call: call.data.startswith("approve_"))
def approve_user(call):
    user_id = int(call.data.split("_")[1])
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(KeyboardButton("📡 Signal olish"))
    bot.send_message(user_id, "✅ Tekshiruv muvaffaqiyatli yakunlandi!\n📡 Endi signal olishingiz mumkin:", reply_markup=markup)
    bot.answer_callback_query(call.id, "✅ Foydalanuvchi tasdiqlandi!")

@bot.callback_query_handler(func=lambda call: call.data.startswith("cancel_"))
def cancel_user(call):
    user_id = int(call.data.split("_")[1])
    bot.send_message(user_id, "❌ So‘rovingiz bekor qilindi.")
    bot.answer_callback_query(call.id, "❌ So‘rov bekor qilindi!")

# ==== SIGNAL OLISH ====
@bot.message_handler(func=lambda msg: msg.text == "📡 Signal olish")
def send_signal(message):
    img = random.choice(signal_images)
    caption = (
        "📡 <b>Signal:</b> Ko‘rsatilgan qatorni tanlang!\n"
        "━━━━━━━━━━━━━━━━━━━\n"
        "🤖 <b>Diqqat e’tiborli bo‘ling!</b>\n"
        "Bizning <b>APK</b> dan foydalanmasangiz, ushbu signal sizda ishlamaydi ⚠️\n\n"
        "📱 <b>Bizning APK kanal:</b>\n"
        "<a href='https://t.me/SOFT_BONUS'>@SOFT_BONUS</a>"
    )
    with open(img, "rb") as photo:
        bot.send_photo(message.chat.id, photo, caption=caption, parse_mode="HTML")

# ==== ADMIN PANEL ====
@bot.message_handler(commands=['admin'])
def admin_panel(message):
    if message.from_user.id != ADMIN_ID:
        return
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("📊 Statistika", "✉️ Habar yuborish")
    markup.add("❌ Chiqish")
    bot.send_message(message.chat.id, "🔐 Admin panelga xush kelibsiz!", reply_markup=markup)

# ==== STATISTIKA ====
@bot.message_handler(func=lambda msg: msg.text == "📊 Statistika" and msg.from_user.id == ADMIN_ID)
def show_stats(message):
    users = db_fetchall("SELECT user_id FROM users")
    total = len(users)
    active = blocked = 0
    for (user_id,) in users:
        try:
            bot.send_chat_action(user_id, "typing")
            active += 1
        except:
            blocked += 1
    bot.send_message(message.chat.id, f"📊 Statistika:\n👥 Umumiy: {total}\n✅ Aktiv: {active}\n⛔️ Bloklagan: {blocked}")

# ==== HABAR YUBORISH ====
@bot.message_handler(func=lambda msg: msg.text == "✉️ Habar yuborish" and msg.from_user.id == ADMIN_ID)
def enable_broadcast(message):
    broadcast_mode[message.from_user.id] = True
    bot.send_message(message.chat.id, "✉️ Yubormoqchi bo‘lgan xabarni kiriting:")

@bot.message_handler(content_types=['text', 'photo', 'video', 'voice', 'animation', 'document'])
def broadcast_message(message):
    if message.from_user.id == ADMIN_ID and broadcast_mode.get(message.from_user.id):
        users = db_fetchall("SELECT user_id FROM users")
        sent = failed = 0
        for (user_id,) in users:
            try:
                if message.content_type == "text":
                    bot.send_message(user_id, message.text)
                elif message.content_type == "photo":
                    bot.send_photo(user_id, message.photo[-1].file_id, caption=message.caption or "")
                elif message.content_type == "video":
                    bot.send_video(user_id, message.video.file_id, caption=message.caption or "")
                elif message.content_type == "voice":
                    bot.send_voice(user_id, message.voice.file_id, caption=message.caption or "")
                elif message.content_type == "animation":
                    bot.send_animation(user_id, message.animation.file_id, caption=message.caption or "")
                elif message.content_type == "document":
                    bot.send_document(user_id, message.document.file_id, caption=message.caption or "")
                sent += 1
            except:
                failed += 1
        broadcast_mode[message.from_user.id] = False
        bot.send_message(message.chat.id, f"✅ Yuborildi: {sent}\n❌ Yetib bormadi: {failed}")

# ==== CHIQISH ====
@bot.message_handler(func=lambda msg: msg.text == "❌ Chiqish" and msg.from_user.id == ADMIN_ID)
def exit_admin(message):
    broadcast_mode[message.from_user.id] = False
    bot.send_message(message.chat.id, "✅ Admin paneldan chiqdingiz.", reply_markup=ReplyKeyboardMarkup(resize_keyboard=True))

print("🤖 Bot ishga tushdi...")
bot.infinity_polling(skip_pending=True)



