import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = "8022852158:AAEeT7WojyxzpVLj68Ra9ntwqaohBZQpEV8"

# MULTIPLE ADMINS
ADMIN_IDS = [8005599287, 7532038833]

bot = telebot.TeleBot(TOKEN, threaded=True, num_threads=20)

user_pack = {}
user_qty = {}
waiting_utr = {}
custom_qty_users = {}

# Voucher codes
vouchers = {
    "v500": "SVI08UWYEOQ7OQ",
    "v1000": "SVCZHJAGLHQGI",
    "v2000": "SVDHYO68PBAH7H",
    "v4000": "SVHIJAOKAPG6BA"
}

# PRICES
prices = {
    "v500": 10,
    "v1000": 120,
    "v2000": 279,
    "v4000": 399
}

# START
@bot.message_handler(commands=['start'])
def start(message):

    name = message.from_user.first_name

    text = f"""
🤖 *Bot by SheinXscript*

👋 Welcome {name}

🎉 *Shein Voucher Store*

✨ Best Price Guaranteed  
⚡ Instant Delivery (2 min)
"""

    markup = InlineKeyboardMarkup(row_width=2)

    markup.add(
        InlineKeyboardButton("🛒 Buy Voucher", callback_data="buy"),
        InlineKeyboardButton("ℹ️ How It Works", callback_data="info"),
        InlineKeyboardButton("📩 Contact Us", url="https://t.me/Tulip_qvv")
    )

    bot.send_message(message.chat.id, text, parse_mode="Markdown", reply_markup=markup)


# HOW IT WORKS
@bot.callback_query_handler(func=lambda call: call.data == "info")
def info(call):

    text = """
ℹ️ *How It Works*

1️⃣ Buy Voucher select करो  
2️⃣ Pack choose करो  
3️⃣ Quantity select करो  

💳 Payment करो (QR से)

📩 UTR send करो  

⚡ 2 मिनट में voucher मिलेगा
"""

    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("⬅️ Back", callback_data="back"))

    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="Markdown", reply_markup=markup)


# BACK
@bot.callback_query_handler(func=lambda call: call.data == "back")
def back(call):

    name = call.from_user.first_name

    text = f"""
🤖 *Bot by SheinXscript*

👋 Welcome {name}

🎉 *Shein Voucher Store*

✨ Best Price Guaranteed  
⚡ Instant Delivery (2 min)
"""

    markup = InlineKeyboardMarkup(row_width=2)

    markup.add(
        InlineKeyboardButton("🛒 Buy Voucher", callback_data="buy"),
        InlineKeyboardButton("ℹ️ How It Works", callback_data="info"),
        InlineKeyboardButton("📩 Contact Us", url="https://t.me/Tulip_qvv")
    )

    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="Markdown", reply_markup=markup)


# BUY MENU
@bot.callback_query_handler(func=lambda call: call.data == "buy")
def buy(call):

    text = "🛒 *Select Voucher Pack*"

    markup = InlineKeyboardMarkup(row_width=1)

    markup.add(
        InlineKeyboardButton("💰 500 → 500 (₹10) | Min 5", callback_data="v500"),
        InlineKeyboardButton("💰 1000 → 1000 (₹120)", callback_data="v1000"),
        InlineKeyboardButton("💰 2000 → 2000 (₹279)", callback_data="v2000"),
        InlineKeyboardButton("💰 4000 → 4000 (₹399)", callback_data="v4000")
    )

    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="Markdown", reply_markup=markup)


# SELECT QTY
@bot.callback_query_handler(func=lambda call: call.data in ["v500","v1000","v2000","v4000"])
def select_qty(call):

    user_pack[call.from_user.id] = call.data

    markup = InlineKeyboardMarkup(row_width=2)

    markup.add(
        InlineKeyboardButton("1",callback_data="qty_1"),
        InlineKeyboardButton("2",callback_data="qty_2"),
        InlineKeyboardButton("3",callback_data="qty_3"),
        InlineKeyboardButton("Custom Qty",callback_data="custom_qty")
    )

    bot.send_message(call.message.chat.id,"📦 Select Quantity",reply_markup=markup)


# QTY BUTTON
@bot.callback_query_handler(func=lambda call: call.data.startswith("qty_"))
def set_qty(call):

    qty = int(call.data.split("_")[1])
    pack = user_pack.get(call.from_user.id)

    if pack == "v500" and qty < 5:
        bot.answer_callback_query(call.id,"Min qty = 5")
        return

    user_qty[call.from_user.id] = qty
    send_payment(call.message.chat.id,call.from_user.id)


# CUSTOM QTY
@bot.callback_query_handler(func=lambda call: call.data == "custom_qty")
def custom_qty(call):

    custom_qty_users[call.from_user.id] = True
    bot.send_message(call.message.chat.id,"Send quantity (Max 50)")


@bot.message_handler(func=lambda m: m.from_user.id in custom_qty_users)
def get_custom_qty(message):

    qty = int(message.text)
    pack = user_pack.get(message.from_user.id)

    if pack == "v500" and qty < 5:
        bot.send_message(message.chat.id,"Minimum 5 required")
        return

    user_qty[message.from_user.id] = qty
    custom_qty_users.pop(message.from_user.id)

    send_payment(message.chat.id,message.from_user.id)


# PAYMENT
def send_payment(chat_id,user_id):

    pack = user_pack[user_id]
    qty = user_qty[user_id]

    total = prices[pack] * qty

    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("✅ Verify Payment", callback_data="verify"))

    bot.send_photo(
        chat_id,
        open("qr.png","rb"),
        caption=f"""
💳 *Payment Details*

🎁 Voucher: ₹{pack.replace("v","")}
📦 Qty: {qty}

💰 Total: ₹{total}

1️⃣ Pay via QR  
2️⃣ Click Verify  
3️⃣ Send UTR
""",
        parse_mode="Markdown",
        reply_markup=markup
    )


# VERIFY
@bot.callback_query_handler(func=lambda call: call.data == "verify")
def verify(call):

    waiting_utr[call.from_user.id] = True
    bot.send_message(call.message.chat.id,"📩 Send UTR")


# RECEIVE UTR
@bot.message_handler(func=lambda m: m.from_user.id in waiting_utr)
def get_utr(message):

    user_id = message.from_user.id
    pack = user_pack[user_id]
    qty = user_qty[user_id]

    waiting_utr.pop(user_id)

    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton("✅ Approve",callback_data=f"approve_{user_id}_{pack}_{qty}"),
        InlineKeyboardButton("❌ Reject",callback_data=f"reject_{user_id}")
    )

    for admin in ADMIN_IDS:
        bot.send_message(
            admin,
            f"""
💰 Payment Request

👤 {message.from_user.first_name}
🆔 {user_id}

📦 {pack} | Qty {qty}
💬 UTR: {message.text}
""",
            reply_markup=markup
        )


# APPROVE
@bot.callback_query_handler(func=lambda call: call.data.startswith("approve"))
def approve(call):

    if call.from_user.id not in ADMIN_IDS:
        return

    data = call.data.split("_")

    user_id = int(data[1])
    pack = data[2]
    qty = int(data[3])

    code = vouchers.get(pack)

    msg = "🎁 *Here's your voucher, enjoy!*\n\n"

    for i in range(qty):
        msg += f"{i+1}. `{code}`\n"

    msg += "\n⚠️ If code shows *invalid* or *already redeemed*, please contact admin."

    bot.send_message(user_id,msg,parse_mode="Markdown")

    bot.edit_message_text("✅ Approved",call.message.chat.id,call.message.message_id)


# REJECT
@bot.callback_query_handler(func=lambda call: call.data.startswith("reject"))
def reject(call):

    if call.from_user.id not in ADMIN_IDS:
        return

    user_id = int(call.data.split("_")[1])

    bot.send_message(user_id,"❌ Payment not found")

    bot.edit_message_text("❌ Rejected",call.message.chat.id,call.message.message_id)


print("Bot Running...")
bot.infinity_polling(timeout=10, long_polling_timeout=5)
