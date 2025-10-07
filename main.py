import telebot
from PIL import Image, ImageEnhance, ImageOps, ImageFilter
import io

# --- توکن ربات ---
TOKEN = "8311179940:AAGzKA9C2wiMoCGbuiXDyaqocBBk39D80Iw"
bot = telebot.TeleBot(TOKEN)

# --- حالت کاربر ---
user_state = {}

# --- منوی اصلی ---
def main_menu(chat_id):
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("🖤 سیاه‌وسفید", "✨ روشن‌تر", "🌈 فانتزی")
    markup.row("🔄 برعکس رنگ", "🌙 تاریکی شب", "🔆 روشنایی طبیعی")
    markup.row("❄️ سردتر", "🔥 گرم‌تر", "💧 بلور / تار")
    bot.send_message(chat_id, "یک افکت انتخاب کن 👇", reply_markup=markup)

# --- شروع ---
@bot.message_handler(commands=['start'])
def start_message(message):
    bot.send_message(message.chat.id, "سلام 👋\nمن ربات حرفه‌ای ادیت عکس هستم! هر افکت رو که بخوای انتخاب کن، بعد عکس رو بفرست 🎨")
    main_menu(message.chat.id)

# --- انتخاب افکت ---
@bot.message_handler(func=lambda msg: msg.text in [
    "🖤 سیاه‌وسفید", "✨ روشن‌تر", "🌈 فانتزی",
    "🔄 برعکس رنگ", "🌙 تاریکی شب", "🔆 روشنایی طبیعی",
    "❄️ سردتر", "🔥 گرم‌تر", "💧 بلور / تار"])
def effect_choice(message):
    user_state[message.chat.id] = message.text
    bot.send_message(message.chat.id, "عکست رو بفرست 📸")

# --- دریافت عکس ---
@bot.message_handler(content_types=['photo'])
def handle_photo(message):
    chat_id = message.chat.id
    if chat_id not in user_state:
        bot.send_message(chat_id, "اول یکی از افکت‌ها را انتخاب کن 👇")
        main_menu(chat_id)
        return

    effect = user_state[chat_id]
    file_info = bot.get_file(message.photo[-1].file_id)
    downloaded = bot.download_file(file_info.file_path)
    image = Image.open(io.BytesIO(downloaded))

    # --- افکت‌ها ---
    if effect == "🖤 سیاه‌وسفید":
        image = ImageOps.grayscale(image)
    elif effect == "✨ روشن‌تر":
        enhancer = ImageEnhance.Brightness(image)
        image = enhancer.enhance(1.5)
    elif effect == "🌈 فانتزی":
        image = ImageEnhance.Color(image).enhance(2)
    elif effect == "🔄 برعکس رنگ":
        image = ImageOps.invert(image.convert("RGB"))
    elif effect == "🌙 تاریکی شب":
        enhancer = ImageEnhance.Brightness(image)
        image = enhancer.enhance(0.6)
    elif effect == "🔆 روشنایی طبیعی":
        enhancer = ImageEnhance.Brightness(image)
        image = enhancer.enhance(1.2)
    elif effect == "❄️ سردتر":
        r, g, b = image.split()
        b = b.point(lambda i: i*1.2)
        image = Image.merge("RGB", (r, g, b))
    elif effect == "🔥 گرم‌تر":
        r, g, b = image.split()
        r = r.point(lambda i: min(int(i*1.2),255))
        image = Image.merge("RGB", (r, g, b))
    elif effect == "💧 بلور / تار":
        image = image.filter(ImageFilter.GaussianBlur(radius=2))

    # --- آماده‌سازی ارسال ---
    output = io.BytesIO()
    image.save(output, format="JPEG")
    output.seek(0)

    bot.send_photo(chat_id, output, caption=f"✅ افکت '{effect}' اعمال شد!")
    main_menu(chat_id)

# --- اجرا ---
bot.polling()