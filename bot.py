import os
import random
import threading
import time
import requests
import telebot
from telebot import types

BOT_TOKEN = os.getenv("BOT_TOKEN", "8706926940:AAEmNIA8ZRbIg9UT8tO6M_4Us3QEQhofi04")
SMS_GROUP_ID = int(os.getenv("SMS_GROUP_ID", "-1006047903375"))
BASE_API = os.getenv("BASE_API", "https://tempnum.myz.info/api")

CHANNEL_URL = "https://t.me/+jY0ecHUPkDk0ZDQ8"
NUMBER_BOT_URL = "https://t.me/raja_fast_otp_bot"
PROXY_URL = "https://t.me/raja_fast_otp_bot"

bot = telebot.TeleBot(BOT_TOKEN)

SERVICES = {
    "WhatsApp": "whatsapp",
    "Telegram": "telegram",
    "TikTok": "tiktok",
    "Instagram": "instagram",
    "Facebook": "facebook",
}

COUNTRY_FLAGS = {
    "united kingdom": "🇬🇧",
    "gb": "🇬🇧",
    "pakistan": "🇵🇰",
    "pk": "🇵🇰",
    "cambodia": "🇰🇭",
    "afghanistan": "🇦🇫",
    "saudi arabia": "🇸🇦",
    "guinea": "🇬🇳",
}

SERVICE_ICONS = {
    "telegram": "✈️",
    "tg": "✈️",
    "whatsapp": "🟢",
    "ws": "🟢",
    "facebook": "📘",
    "fb": "📘",
    "instagram": "📸",
    "tiktok": "🎵",
}

last_seen_sms_id = None


def main_reply_keyboard():
  kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
  kb.row(types.KeyboardButton("Get Number"))
  kb.row(types.KeyboardButton("Services"), types.KeyboardButton("Channel"))
  return kb


def services_inline_keyboard():
  kb = types.InlineKeyboardMarkup(row_width=2)
  btns = [
      types.InlineKeyboardButton(text=label, callback_data=f"srv:{slug}")
      for label, slug in SERVICES.items()
  ]
  kb.add(*btns)
  return kb


def fetch_ranges(service_slug, page=1, limit=30):
  r = requests.get(
      f"{BASE_API}/number",
      params={"service": service_slug, "page": page, "limit": limit},
      timeout=15,
  )
  r.raise_for_status()
  return r.json()


def build_ranges_keyboard(service_slug, items):
  kb = types.InlineKeyboardMarkup(row_width=2)
  btns = []
  for idx, row in enumerate(items):
    rng = row.get("range") or row.get("country") or "Unknown"
    stock = row.get("numberstock", 0)
    btns.append(
        types.InlineKeyboardButton(
            text=f"{rng} - {stock:,}",
            callback_data=f"rng:{service_slug}:{idx}",
        )
    )
  kb.add(*btns)
  kb.row(
      types.InlineKeyboardButton(text="⬅️ Back to Services", callback_data="back_srv")
  )
  return kb


def build_number_actions_keyboard(service_slug, idx):
  kb = types.InlineKeyboardMarkup(row_width=2)
  kb.row(
      types.InlineKeyboardButton(
          text="🔄 Next Number", callback_data=f"rng:{service_slug}:{idx}"
      ),
      types.InlineKeyboardButton(
          text="⬅️ Ranges", callback_data=f"srv:{service_slug}"
      ),
  )
  return kb


@bot.message_handler(commands=["start"])
def cmd_start(message):
  bot.send_message(
      message.chat.id,
      "Assalam-o-Alaikum!\nNumber lene ke liye *Get Number* dabayein.",
      parse_mode="Markdown",
      reply_markup=main_reply_keyboard(),
  )
  bot.send_message(
      message.chat.id,
      "Select a service below:",
      reply_markup=services_inline_keyboard(),
  )


@bot.message_handler(func=lambda m: m.text in ["Get Number", "Services"])
def cmd_get_number(message):
  bot.send_message(
      message.chat.id,
      "Select a service below:",
      reply_markup=services_inline_keyboard(),
  )


@bot.message_handler(func=lambda m: m.text == "Channel")
def cmd_channel(message):
  kb = types.InlineKeyboardMarkup()
  kb.add(types.InlineKeyboardButton(text="Join Channel", url=CHANNEL_URL))
  bot.send_message(message.chat.id, "Hamara channel join karein:", reply_markup=kb)


@bot.callback_query_handler(func=lambda call: call.data == "back_srv")
def cb_back_srv(call):
  bot.answer_callback_query(call.id)
  bot.edit_message_text(
      chat_id=call.message.chat.id,
      message_id=call.message.message_id,
      text="Select a service below:",
      reply_markup=services_inline_keyboard(),
  )


@bot.callback_query_handler(func=lambda call: call.data.startswith("srv:"))
def cb_service(call):
  service_slug = call.data.split(":", 1)[1]
  bot.answer_callback_query(call.id, text="Stock load ho raha hai...")
  try:
    res = fetch_ranges(service_slug, page=1, limit=30)
    items = res.get("data") or []
    if not items:
      bot.send_message(
          call.message.chat.id,
          f"{service_slug} ke liye koi range/stock available nahi hai.",
      )
      return
    kb = build_ranges_keyboard(service_slug, items)
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=f"*{service_slug.upper()}* — Available Ranges & Stock",
        parse_mode="Markdown",
        reply_markup=kb,
    )
  except Exception as e:
    bot.send_message(call.message.chat.id, f"Error: {e}")


@bot.callback_query_handler(func=lambda call: call.data.startswith("rng:"))
def cb_range(call):
  _, service_slug, idx_str = call.data.split(":", 2)
  idx = int(idx_str)
  bot.answer_callback_query(call.id, text="Number nikal raha hai...")
  try:
    res = fetch_ranges(service_slug, page=1, limit=30)
    items = res.get("data") or []
    if idx >= len(items):
      bot.send_message(call.message.chat.id, "List refresh hui hai, dobara try karein.")
      return
    row = items[idx]
    rng = row.get("range") or row.get("country") or "Unknown"
    stock = row.get("numberstock", 0)
    numbers = row.get("numbers") or []

    if numbers:
      raw_num = str(random.choice(numbers)).strip()
      plus_num = raw_num if raw_num.startswith("+") else f"+{raw_num}"
      digits_only = "".join(ch for ch in raw_num if ch.isdigit())
      msg = (
          f"*Service:* {service_slug.upper()}\n"
          f"*Range:* {rng} (Stock: {stock:,})\n\n"
          f"*Number (+):* `{plus_num}`\n"
          f"*Number:* `{digits_only}`"
      )
      bot.send_message(
          call.message.chat.id,
          msg,
          parse_mode="Markdown",
          reply_markup=build_number_actions_keyboard(service_slug, idx),
      )
    else:
      bot.send_message(
          call.message.chat.id,
          f"*Range:* {rng} (Stock: {stock:,})\nNumbers list khali hai.",
          parse_mode="Markdown",
      )
  except Exception as e:
    bot.send_message(call.message.chat.id, f"Error: {e}")


def mask_number(num_str):
  s = str(num_str or "").strip()
  if not s:
    return "Unknown"
  if not s.startswith("+"):
    s = "+" + s
  last4 = s[-4:] if len(s) >= 4 else s
  return f"{s[:-4]}-TempNum-{last4}"


def extract_prefix(num_str):
  digits = "".join(ch for ch in str(num_str or "") if ch.isdigit())
  return digits[:6] if len(digits) >= 6 else digits


def build_otp_card_markup(otp_code):
  kb = types.InlineKeyboardMarkup(row_width=2)
  kb.row(
      types.InlineKeyboardButton(
          text=f"🔑 {otp_code or 'OTP'}", callback_data=f"otp:{otp_code}"
      ),
      types.InlineKeyboardButton(text="Proxy", url=PROXY_URL),
  )
  kb.row(
      types.InlineKeyboardButton(text="Channel", url=CHANNEL_URL),
      types.InlineKeyboardButton(text="Number", url=NUMBER_BOT_URL),
  )
  return kb


def format_otp_message(item):
  country = str(item.get("country") or "").strip()
  c_low = country.lower()
  flag = COUNTRY_FLAGS.get(c_low, "🌐")
  cc = (
      "GB"
      if "kingdom" in c_low or c_low == "gb"
      else ("PK" if "pakistan" in c_low or c_low == "pk" else country[:2].upper())
  )
  srv = str(item.get("service") or item.get("service_code") or "").lower()
  s_icon = SERVICE_ICONS.get(srv, "📩")
  masked = mask_number(item.get("number"))
  prefix = extract_prefix(item.get("number"))
  rng = item.get("range") or "M"
  otp = item.get("otp") or ""
  return (
      f"{flag} #{cc} • {s_icon} | {masked}\n"
      f"@ Prefix: {prefix} • Range: {rng}\n"
      f"OTP: `{otp}`"
  )


@bot.callback_query_handler(func=lambda call: call.data.startswith("otp:"))
def on_otp_button(call):
  code = call.data.split(":", 1)[1]
  bot.answer_callback_query(call.id, text=f"OTP: {code}", show_alert=False)


def fetch_latest_sms(page=1, limit=10):
  r = requests.get(
      f"{BASE_API}/sms", params={"page": page, "limit": limit}, timeout=15
  )
  r.raise_for_status()
  return r.json()


def sms_poller():
  global last_seen_sms_id
  while True:
    try:
      res = fetch_latest_sms(page=1, limit=10)
      records = res.get("data") or []
      for item in reversed(records):
        sms_id = item.get("id")
        if last_seen_sms_id is None:
          last_seen_sms_id = sms_id
          continue
        if sms_id is not None and sms_id > last_seen_sms_id:
          last_seen_sms_id = sms_id
          bot.send_message(
              SMS_GROUP_ID,
              format_otp_message(item),
              reply_markup=build_otp_card_markup(item.get("otp")),
              parse_mode="Markdown",
          )
    except Exception as e:
      print("SMS Poller error:", e)
    time.sleep(5)


if __name__ == "__main__":
  threading.Thread(target=sms_poller, daemon=True).start()
  while True:
    try:
      print("Bot running...")
      bot.polling(none_stop=True, interval=2, timeout=20)
    except Exception as e:
      print("Polling retry in 5s:", e)
      time.sleep(5)
