import telebot
from telebot import types

# ------------------- تنظیمات اختصاصی شما -------------------
API_TOKEN = '8610372127:AAH5oFiIuizElKaGpkOTga20NU3AqDF2MNQ'
ADMIN_ID = 8766383940
CARD_NUMBER = "6280 2313 3379 3015"
CARD_NAME = "مهدی پورقربان"
SUPPORT_ID = "@Is_PV_Mahdi"

bot = telebot.TeleBot(API_TOKEN)

# دیتابیس ساده موقت
user_balances = {}
user_services = {}
user_states = {}

# ------------------- کیبوردهای ربات -------------------
def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("🛒 خرید سرویس", "📋 سرویس‌های من")
    markup.row("💰 کیف پول", "👥 دعوت دوستان")
    markup.row("👨‍💻 پشتیبانی")
    return markup

def plans_menu():
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("⚡️ ۵ گیگ وایرگارد گیمینگ - ۱۰,۰۰۰ تومان", callback_data="buy_5gb"))
    markup.add(types.InlineKeyboardButton("⚡️ ۱۰ گیگ وایرگارد گیمینگ - ۲۰,۰۰۰ تومان", callback_data="buy_10gb"))
    markup.add(types.InlineKeyboardButton("⚡️ ۲۰ گیگ وایرگارد گیمینگ - ۴۰,۰۰۰ تومان", callback_data="buy_40gb"))
    markup.add(types.InlineKeyboardButton("⚡️ ۵۰ گیگ وایرگارد گیمینگ - ۱۰۰,۰۰۰ تومان", callback_data="buy_50gb"))
    return markup

def wallet_menu():
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("💳 شارژ حساب (کارت به کارت)", callback_data="charge_wallet"))
    return markup

# ------------------- هندلرهای ربات -------------------

# ۱. دستور استارت
@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_id = message.from_user.id
    if user_id not in user_balances:
        user_balances[user_id] = 0
        user_services[user_id] = []
        
    welcome_text = (
        f"سلام {message.from_user.first_name} عزیز! 🖐✨\n\n"
        "به ربات فروش کانفیگ‌های اختصاصی **وایرگارد گیمینگ** خوش آمدید. 🚀\n"
        "با سرعت بالا، پینگ پایین و بدون قطعی وصل شو!\n\n"
        "👇 از منوی زیر یکی از گزینه‌ها را انتخاب کنید:"
    )
    bot.send_message(message.chat.id, welcome_text, reply_markup=main_menu(), parse_mode="Markdown")

# ۲. خرید سرویس
@bot.message_handler(func=lambda m: m.text == "🛒 خرید سرویس")
def show_plans(message):
    text = (
        "🛍 **پلن‌های وایرگارد گیمینگ (پینگ پایین و سرعت بالا)**\n\n"
        "لطفاً پلن مورد نظر خود را انتخاب کنید:"
    )
    bot.send_message(message.chat.id, text, reply_markup=plans_menu(), parse_mode="Markdown")

# کلیک روی پلن‌های خرید
@bot.callback_query_handler(func=lambda call: call.data.startswith("buy_"))
def process_plan_buy(call):
    bot.answer_callback_query(call.id) # پاسخ سریع به کلیک
    
    plans = {
        "buy_5gb": {"name": "۵ گیگ وایرگارد گیمینگ", "price": 10000},
        "buy_10gb": {"name": "۱۰ گیگ وایرگارد گیمینگ", "price": 20000},
        "buy_40gb": {"name": "۲۰ گیگ وایرگارد گیمینگ", "price": 40000},
        "buy_50gb": {"name": "۵۰ گیگ وایرگارد گیمینگ", "price": 100000},
    }
    
    selected_plan = plans.get(call.data)
    user_id = call.from_user.id
    balance = user_balances.get(user_id, 0)
    
    if balance < selected_plan["price"]:
        text = (
            f"📌 **جزئیات سفارش:**\n"
            f"▫️ سرویس: {selected_plan['name']}\n"
            f"▫️ قیمت: {selected_plan['price']:,} تومان\n\n"
            f"❌ **موجودی کیف پول شما کافی نیست!**\n"
            f"موجودی فعلی: {balance:,} تومان\n\n"
            f"لطفاً ابتدا از بخش «💰 کیف پول» حساب خود را شارژ کنید."
        )
        bot.edit_message_text(text, chat_id=call.message.chat.id, message_id=call.message.message_id, parse_mode="Markdown")
    else:
        # کسر از موجودی
        user_balances[user_id] -= selected_plan["price"]
        
        # ذخیره در سرویس‌ها
        user_services.setdefault(user_id, []).append({
            "name": selected_plan["name"],
            "traffic": selected_plan["name"].split()[0],
            "expire": "یک ماهه"
        })
        
        # پیام به کاربر
        bot.edit_message_text(
            "⏳ **لطفاً صبر کنید...**\n\n"
            "سرویس شما در حال ساخت است. به‌محض آماده‌سازی، مشخصات کانفیگ برای شما ارسال می‌شود. 🚀",
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            parse_mode="Markdown"
        )
        
        # ارسال پیام به ادمین برای ساخت دستی
        admin_text = (
            "🔔 **سفارش جدید دریافت شد!**\n\n"
            f"👤 کاربر: {call.from_user.full_name} (@{call.from_user.username})\n"
            f"🆔 آیدی عددی: `{user_id}`\n"
            f"📦 سرویس خریداری شده: {selected_plan['name']}\n"
            f"💵 مبلغ: {selected_plan['price']:,} تومان\n\n"
            "⚠️ لطفاً سرویس را بسازید و برای کاربر ارسال کنید."
        )
        bot.send_message(ADMIN_ID, admin_text, parse_mode="Markdown")

# ۳. سرویس‌های من
@bot.message_handler(func=lambda m: m.text == "📋 سرویس‌های من")
def show_my_services(message):
    user_id = message.from_user.id
    services = user_services.get(user_id, [])
    
    if not services:
        bot.send_message(message.chat.id, "❌ شما در حال حاضر هیچ سرویس فعالی ندارید.")
        return
        
    text = "📱 **سرویس‌های خریداری شده شما:**\n\n"
    for i, s in enumerate(services, 1):
        text += (
            f"🔹 **سرویس شماره {i}**\n"
            f"▫️ نام: {s['name']}\n"
            f"▫️ حجم: {s['traffic']}\n"
            f"▫️ مدت اعتبار: {s['expire']}\n"
            f"▫️ وضعیت: فعال 🟢\n"
            f"-----------------------------------\n"
        )
    bot.send_message(message.chat.id, text, parse_mode="Markdown")

# ۴. کیف پول
@bot.message_handler(func=lambda m: m.text == "💰 کیف پول")
def show_wallet(message):
    user_id = message.from_user.id
    balance = user_balances.get(user_id, 0)
    
    text = (
        "💎 **کیف پول حساب شما**\n\n"
        f"💰 موجودی فعلی: **{balance:,} تومان**\n\n"
        "جهت خرید آنلاین سرویس‌ها ابتدا باید حساب خود را شارژ کنید."
    )
    bot.send_message(message.chat.id, text, reply_markup=wallet_menu(), parse_mode="Markdown")

# درخواست ورود مبلغ شارژ
@bot.callback_query_handler(func=lambda call: call.data == "charge_wallet")
def start_charge(call):
    bot.answer_callback_query(call.id)
    user_states[call.from_user.id] = "waiting_for_amount"
    bot.send_message(
        call.message.chat.id,
        "✏️ **لطفاً مبلغ مورد نظر برای شارژ را به تومان وارد کنید:**\n"
        "مثال: 50000"
    )

# ۵. دعوت دوستان (رفرال)
@bot.message_handler(func=lambda m: m.text == "👥 دعوت دوستان")
def refer_friends(message):
    user_id = message.from_user.id
    bot_info = bot.get_me()
    ref_link = f"https://t.me/{bot_info.username}?start={user_id}"
    
    text = (
        "🎁 **سیستم کسب درآمد و دعوت از دوستان**\n\n"
        "با ارسال لینک اختصاصی خود به دوستانتان، آن‌ها را به ربات دعوت کنید و هدیه بگیرید!\n\n"
        f"🔗 **لینک اختصاصی شما:**\n{ref_link}"
    )
    bot.send_message(message.chat.id, text)

# ۶. پشتیبانی
@bot.message_handler(func=lambda m: m.text == "👨‍💻 پشتیبانی")
def support(message):
    text = (
        "👨‍💻 **بخش پشتیبانی و ارتباط با ما**\n\n"
        "برای خرید مستقیم، ارسال رسید، یا حل مشکلات سرویس با آیدی زیر در ارتباط باشید:\n\n"
        f"🆔 **پشتیبانی:** {SUPPORT_ID}"
    )
    bot.send_message(message.chat.id, text)

# دریافت متن کلی برای شارژ حساب
@bot.message_handler(func=lambda m: user_states.get(m.from_user.id) == "waiting_for_amount")
def process_charge_amount(message):
    if not message.text.isdigit():
        bot.send_message(message.chat.id, "❌ لطفاً مبلغ را فقط به صورت عدد وارد کنید.")
        return
        
    amount = int(message.text)
    user_states[message.from_user.id] = None
    
    text = (
        f"💳 **اطلاعات واریز جهت شارژ کیف پول**\n\n"
        f"💵 مبلغ درخواستی: **{amount:,} تومان**\n\n"
        f"🔹 شماره کارت:\n`{CARD_NUMBER}`\n"
        f"👤 به نام: **{CARD_NAME}**\n\n"
        f"⚠️ **توجه بسیار مهم:**\n"
        f"پس از واریز، عکس رسید خود را به آیدی پشتیبانی ({SUPPORT_ID}) ارسال فرمایید تا حساب شما شارژ شود.\n\n"
        f"🔴 **تذکر:** طبق قوانین، تمامی رسیدهای فیک یا دستکاری‌شده بلافاصله توسط سیستم هوشمند شناسایی و کاربر برای همیشه مسدود خواهد شد!"
    )
    bot.send_message(message.chat.id, text, parse_mode="Markdown")

# ------------------- اجرای ربات -------------------
print("🤖 ربات با موفقیت روشن شد و آماده پاسخگویی سریع است...")
bot.infinity_polling()
  
