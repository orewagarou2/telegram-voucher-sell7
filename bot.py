import telebot
import time
import threading
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = "8022852158:AAEeT7WojyxzpVLj68Ra9ntwqaohBZQpEV8"

ADMIN_ID = 8005599287

bot = telebot.TeleBot(TOKEN)

user_pack = {}
user_qty = {}
waiting_utr = {}
support_users = {}
custom_qty_users = {}

# Voucher codes
vouchers = {
    "v500": "SVI08UWYEOQ7OQ",
    "v1000": "SVCZHJAGLHQGI",
    "v2000": "SVDHYOPBAH7H",
    "v4000": "SVHIJAOKAPG6BA"
}

# Prices
prices = {
    "v500": 10,
    "v1000": 80,
    "v2000": 150,
    "v4000": 300
}

# START
@bot.message_handler(commands=['start'])
def start(message):

    name = message.from_user.first_name

    text = f"""
👋 Welcome {name}

🎉 Welcome to *SheinVoucherVault*

Best Price Guaranteed  
Instant Voucher Delivery
"""

    markup = InlineKeyboardMarkup(row_width=2)

    markup.add(
        InlineKeyboardButton("🛒 Buy Voucher", callback_data="buy"),
        InlineKeyboardButton("ℹ️ How It Works", callback_data="info"),
        InlineKeyboardButton("💬 Support", callback_data="support")
    )

    bot.send_message(message.chat.id,text,parse_mode="Markdown",reply_markup=markup)


# HOW IT WORKS
@bot.callback_query_handler(func=lambda call: call.data == "info")
def info(call):

    bot.answer_callback_query(call.id)

    text = """
ℹ️ *How It Works*

1️⃣ Click *Buy Voucher*

2️⃣ Select voucher pack

3️⃣ Choose quantity

4️⃣ Pay using QR code

5️⃣ Click *Check Verification*

6️⃣ Send your UTR

⏳ After verification you will receive your voucher code within *2 minutes*
"""

    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("⬅️ Back", callback_data="back"))

    bot.edit_message_text(
        text,
        call.message.chat.id,
        call.message.message_id,
        parse_mode="Markdown",
        reply_markup=markup
    )


# SUPPORT BUTTON
@bot.callback_query_handler(func=lambda call: call.data == "support")
def support(call):

    bot.answer_callback_query(call.id)

    support_users[call.from_user.id] = True

    bot.send_message(
        call.message.chat.id,
        "💬 *Support*\n\nType your message here.\nOur team will reply soon.",
        parse_mode="Markdown"
    )


# SUPPORT MESSAGE
@bot.message_handler(func=lambda m: m.from_user.id in support_users)
def support_message(message):

    support_users.pop(message.from_user.id)

    bot.send_message(
        ADMIN_ID,
        f"""
📩 New Support Message

User: {message.from_user.first_name}
ID: {message.from_user.id}

Message:
{message.text}
"""
    )

    bot.send_message(
        message.chat.id,
        "✅ Message sent to support. We will reply soon."
    )


# BACK BUTTON
@bot.callback_query_handler(func=lambda call: call.data == "back")
def back(call):

    bot.answer_callback_query(call.id)

    name = call.from_user.first_name

    text = f"""
👋 Welcome {name}

🎉 Welcome to *SheinVoucherVault*

Best Price Guaranteed  
Instant Voucher Delivery
"""

    markup = InlineKeyboardMarkup(row_width=2)

    markup.add(
        InlineKeyboardButton("🛒 Buy Voucher", callback_data="buy"),
        InlineKeyboardButton("ℹ️ How It Works", callback_data="info"),
        InlineKeyboardButton("💬 Support", callback_data="support")
    )

    bot.edit_message_text(
        text,
        call.message.chat.id,
        call.message.message_id,
        parse_mode="Markdown",
        reply_markup=markup
    )


# BUY MENU
@bot.callback_query_handler(func=lambda call: call.data == "buy")
def buy(call):

    text = "🛒 Select Voucher Pack"

    markup = InlineKeyboardMarkup(row_width=1)

    markup.add(
        InlineKeyboardButton("💰 500 → 500 (₹10) | Min 5 Qty", callback_data="v500"),
        InlineKeyboardButton("💰 1000 → 1000 (₹80)", callback_data="v1000"),
        InlineKeyboardButton("💰 2000 → 2000 (₹150)", callback_data="v2000"),
        InlineKeyboardButton("💰 4000 → 4000 (₹300)", callback_data="v4000")
    )

    bot.edit_message_text(text,call.message.chat.id,call.message.message_id,reply_markup=markup)

# SELECT QTY
@bot.callback_query_handler(func=lambda call: call.data in ["v500","v1000","v2000","v4000"])
def select_qty(call):

    user_pack[call.from_user.id] = call.data

    markup = InlineKeyboardMarkup(row_width=2)

    markup.add(
        InlineKeyboardButton("1",callback_data="qty_1"),
        InlineKeyboardButton("2",callback_data="qty_2"),
        InlineKeyboardButton("3",callback_data="qty_3"),
        InlineKeyboardButton("Customer Qty",callback_data="custom_qty")
    )

    bot.send_message(call.message.chat.id,"📦 Select Quantity",reply_markup=markup)

# QTY BUTTON
@bot.callback_query_handler(func=lambda call: call.data.startswith("qty_"))
def set_qty(call):

    qty = int(call.data.split("_")[1])
    pack = user_pack.get(call.from_user.id)

    if pack == "v500" and qty < 5:
        bot.answer_callback_query(call.id,"Minimum qty is 5 for 500 voucher")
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
        bot.send_message(message.chat.id,"Minimum 5 qty required")
        return

    user_qty[message.from_user.id] = qty
    custom_qty_users.pop(message.from_user.id)

    send_payment(message.chat.id,message.from_user.id)

# PAYMENT MESSAGE
def send_payment(chat_id,user_id):

    pack = user_pack[user_id]
    qty = user_qty[user_id]

    price = prices[pack]
    total = price * qty

    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("✅ Check Verification", callback_data="verify"))

    bot.send_photo(
        chat_id,
        open("qr.png","rb"),
        caption=f"""
💳 Payment Details

Voucher: ₹{pack.replace("v","")}
Quantity: {qty}

Amount to Pay: ₹{total}

1️⃣ Pay using QR  
2️⃣ Click Check Verification  
3️⃣ Send your UTR
""",
        reply_markup=markup
    )

# VERIFY
@bot.callback_query_handler(func=lambda call: call.data == "verify")
def verify(call):

    waiting_utr[call.from_user.id] = True
    bot.send_message(call.message.chat.id,"📩 Send your UTR number")

# RECEIVE UTR
@bot.message_handler(func=lambda m: m.from_user.id in waiting_utr)
def get_utr(message):

    user_id = message.from_user.id
    pack = user_pack.get(user_id)
    qty = user_qty.get(user_id)
    utr = message.text

    waiting_utr.pop(user_id)

    markup = InlineKeyboardMarkup()

    markup.add(
        InlineKeyboardButton("✅ Approve",callback_data=f"approve_{user_id}_{pack}_{qty}"),
        InlineKeyboardButton("❌ Reject",callback_data=f"reject_{user_id}")
    )

    bot.send_message(
        ADMIN_ID,
        f"""
💰 New Payment Request

User: {message.from_user.first_name}
ID: {user_id}

Pack: {pack}
Qty: {qty}

UTR: {utr}
""",
        reply_markup=markup
    )

# ADMIN APPROVE
@bot.callback_query_handler(func=lambda call: call.data.startswith("approve"))
def approve(call):

    data = call.data.split("_")

    user_id = int(data[1])
    pack = data[2]
    qty = int(data[3])

    code = vouchers.get(pack)

    msg = "🎁 Your Voucher Codes\n\n"

    for i in range(qty):
        msg += f"{i+1}. {code}\n"

    bot.send_message(user_id,msg)

    bot.edit_message_text("✅ Payment Approved",call.message.chat.id,call.message.message_id)

# ADMIN REJECT
@bot.callback_query_handler(func=lambda call: call.data.startswith("reject"))
def reject(call):

    data = call.data.split("_")

    user_id = int(data[1])

    bot.send_message(user_id,"❌ Payment not found. Please check your UTR.")

    bot.edit_message_text("❌ Payment Rejected",call.message.chat.id,call.message.message_id)

print("Bot Running...")
bot.infinity_polling()