import warnings

warnings.filterwarnings("ignore")

from datetime import datetime
import html
import json
import os
import random
import threading
import time
from flask import Flask, jsonify, request
import requests
from requests.adapters import HTTPAdapter
import telebot
from telebot import apihelper
from telebot import types
from urllib3.util.retry import Retry

BOT_TOKEN = os.environ.get("BOT_TOKEN", "8706926940:AAEmNIA8ZRbIg9UT8tO6M_4Us3QEQhofi04")
APPROVAL_BOT_TOKEN = os.environ.get("APPROVAL_BOT_TOKEN", "9205831554:AAHpZqtSKKLWxSNAQlwwoMnezMFZRnw3FbM")
    
SMS_GROUP_ID = int(os.environ.get("SMS_GROUP_ID", "-1006047903375"))
BASE_API = os.environ.get("BASE_API", "https://tempnum.myz.info/api")
DATA_FILE = os.environ.get("DATA_FILE", "/tmp/bot_paid_data.json")
WEBHOOK_BASE_URL = os.environ.get("WEBHOOK_BASE_URL", "").strip().rstrip("/")
WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET", "").strip()

ADMIN_IDS = {6121142336}

REQUIRED_GROUP_NAME = "RAJA FAST SERVICE OTP"
REQUIRED_GROUP_URL = os.environ.get(
    "REQUIRED_GROUP_URL", "https://t.me/rajacloner"
)
REQUIRED_GROUP_CHAT_ID = int(
    os.environ.get("REQUIRED_GROUP_CHAT_ID", "-1006047903375")
)

BINANCE_ID = os.environ.get("BINANCE_ID", "1185161524")
BINANCE_NAME = os.environ.get("BINANCE_NAME", "ETHAN RAJA")
USDT_TRC20_ADDRESS = os.environ.get(
    "USDT_TRC20_ADDRESS", "TP11XtE6V6z2CrTTH1ECKPNvQHRzYro4n4"
)

CHANNEL_URL = REQUIRED_GROUP_URL
NUMBER_BOT_URL = os.environ.get(
    "NUMBER_BOT_URL", "https://t.me/raja_fast_otp_bot"
)
PROXY_URL = os.environ.get("PROXY_URL", "https://t.me/raja_fast_otp_bot")
WS_CHECKER_URL = os.environ.get(
    "WS_CHECKER_URL", "https://t.me/raja_fast_otp_bot"
)
CURRENCY = "USDT"

THEME_MODE = "TERRACOTTA_BLUE"

THEMES = {
    "TERRACOTTA_BLUE": {
        "high_stock": "\U0001f535",
        "mid_stock": "\U0001f7e5",
        "empty_stock": "\u26aa",
        "accent": "\U0001f7e2",
        "back_icon": "\u2b05\ufe0f",
    },
    "EMERALD_SLATE": {
        "high_stock": "\U0001f7e2",
        "mid_stock": "\U0001f7e6",
        "empty_stock": "\u26aa",
        "accent": "\U0001f7e2",
        "back_icon": "\u2b05\ufe0f",
    },
    "ROYAL_AMBER": {
        "high_stock": "\U0001f7e1",
        "mid_stock": "\U0001f7e3",
        "empty_stock": "\u26aa",
        "accent": "\U0001f7e1",
        "back_icon": "\u2b05\ufe0f",
    },
}

ACTIVE_THEME = THEMES.get(THEME_MODE, THEMES["TERRACOTTA_BLUE"])
RED_BADGE = "\U0001f534"
GLOBE_FLAG = "\U0001f30d"

OTP_PRICE = 0.30
OTP_TIMEOUT_SECONDS = 600
ACTION_COOLDOWN_SECONDS = 1.0

SERVICE_PRICES = {
    "whatsapp": OTP_PRICE,
    "tiktok": OTP_PRICE,
    "facebook": OTP_PRICE,
    "instagram": OTP_PRICE,
    "telegram": OTP_PRICE,
}

apihelper.CONNECT_TIMEOUT = 15
apihelper.READ_TIMEOUT = 25
apihelper.SESSION_TIME_TO_LIVE = 0

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML", threaded=True)
approval_bot = telebot.TeleBot(
    APPROVAL_BOT_TOKEN, parse_mode="HTML", threaded=True
)
app = Flask(__name__)

data_lock = threading.Lock()
user_action_locks = {}
background_started = False
bg_start_lock = threading.Lock()


def get_user_lock(uid):
  k = str(uid)
  if k not in user_action_locks:
    user_action_locks[k] = threading.Lock()
  return user_action_locks[k]


def create_retry_session():
  sess = requests.Session()
  retry = Retry(
      total=3,
      connect=3,
      read=3,
      backoff_factor=1.0,
      status_forcelist=[429, 500, 502, 503, 504],
      allowed_methods=["GET"],
  )
  adapter = HTTPAdapter(max_retries=retry, pool_connections=5, pool_maxsize=5)
  sess.mount("https://", adapter)
  sess.mount("http://", adapter)
  return sess


session = create_retry_session()

SERVICES_ORDER = [
    ("\U0001f535 Facebook", "facebook"),
    ("\U0001f538 Instagram", "instagram"),
    ("\u2708\ufe0f Telegram", "telegram"),
    ("\U0001f3b5 TikTok", "tiktok"),
    ("\U0001f7e2 WhatsApp", "whatsapp"),
]

SERVICE_ICONS = {
    "whatsapp": "\U0001f7e2",
    "ws": "\U0001f7e2",
    "wa": "\U0001f7e2",
    "tiktok": "\U0001f3b5",
    "tt": "\U0001f3b5",
    "facebook": "\U0001f535",
    "fb": "\U0001f535",
    "instagram": "\U0001f538",
    "ig": "\U0001f538",
    "telegram": "\u2708\ufe0f",
    "tg": "\u2708\ufe0f",
}

ALL_COUNTRIES_MASTER = [
    ("afghanistan", "Afghanistan", "+93", "93", "\U0001f1e6\U0001f1eb"),
    ("albania", "Albania", "+355", "355", "\U0001f1e6\U0001f1f1"),
    ("algeria", "Algeria", "+213", "213", "\U0001f1e9\U0001f1ff"),
    ("andorra", "Andorra", "+376", "376", "\U0001f1e6\U0001f1e9"),
    ("angola", "Angola", "+244", "244", "\U0001f1e6\U0001f1f4"),
    ("argentina", "Argentina", "+54", "54", "\U0001f1e6\U0001f1f7"),
    ("armenia", "Armenia", "+374", "374", "\U0001f1e6\U0001f1f2"),
    ("australia", "Australia", "+61", "61", "\U0001f1e6\U0001f1fa"),
    ("austria", "Austria", "+43", "43", "\U0001f1e6\U0001f1f9"),
    ("azerbaijan", "Azerbaijan", "+994", "994", "\U0001f1e6\U0001f1ff"),
    ("bahrain", "Bahrain", "+973", "973", "\U0001f1e7\U0001f1ed"),
    ("bangladesh", "Bangladesh", "+880", "880", "\U0001f1e7\U0001f1e9"),
    ("belarus", "Belarus", "+375", "375", "\U0001f1e7\U0001f1fe"),
    ("belgium", "Belgium", "+32", "32", "\U0001f1e7\U0001f1ea"),
    ("belize", "Belize", "+501", "501", "\U0001f1e7\U0001f1ff"),
    ("benin", "Benin", "+229", "229", "\U0001f1e7\U0001f1ef"),
    ("bolivia", "Bolivia", "+591", "591", "\U0001f1e7\U0001f1f4"),
    ("brazil", "Brazil", "+55", "55", "\U0001f1e7\U0001f1f7"),
    ("bulgaria", "Bulgaria", "+359", "359", "\U0001f1e7\U0001f1ec"),
    ("cambodia", "Cambodia", "+855", "855", "\U0001f1f0\U0001f1ed"),
    ("cameroon", "Cameroon", "+237", "237", "\U0001f1e8\U0001f1f2"),
    ("canada", "Canada", "+1", "", "\U0001f1e8\U0001f1e6"),
    ("chile", "Chile", "+56", "56", "\U0001f1e8\U0001f1f1"),
    ("china", "China", "+86", "86", "\U0001f1e8\U0001f1f3"),
    ("colombia", "Colombia", "+57", "57", "\U0001f1e8\U0001f1f4"),
    ("croatia", "Croatia", "+385", "385", "\U0001f1ed\U0001f1f7"),
    ("cyprus", "Cyprus", "+357", "357", "\U0001f1e8\U0001f1fe"),
    ("czechia", "Czechia", "+420", "420", "\U0001f1e8\U0001f1ff"),
    ("czech republic", "Czech Republic", "+420", "", "\U0001f1e8\U0001f1ff"),
    ("denmark", "Denmark", "+45", "45", "\U0001f1e9\U0001f1f0"),
    ("ecuador", "Ecuador", "+593", "593", "\U0001f1ea\U0001f1e8"),
    ("egypt", "Egypt", "+20", "20", "\U0001f1ea\U0001f1ec"),
    ("estonia", "Estonia", "+372", "372", "\U0001f1ea\U0001f1ea"),
    ("ethiopia", "Ethiopia", "+251", "251", "\U0001f1ea\U0001f1f9"),
    ("finland", "Finland", "+358", "358", "\U0001f1eb\U0001f1ee"),
    ("france", "France", "+33", "33", "\U0001f1eb\U0001f1f7"),
    ("georgia", "Georgia", "+995", "995", "\U0001f1ec\U0001f1ea"),
    ("germany", "Germany", "+49", "49", "\U0001f1e9\U0001f1ea"),
    ("ghana", "Ghana", "+233", "233", "\U0001f1ec\U0001f1ed"),
    ("greece", "Greece", "+30", "30", "\U0001f1ec\U0001f1f7"),
    ("hungary", "Hungary", "+36", "36", "\U0001f1ed\U0001f1fa"),
    ("india", "India", "+91", "91", "\U0001f1ee\U0001f1f3"),
    ("indonesia", "Indonesia", "+62", "62", "\U0001f1ee\U0001f1e9"),
    ("iran", "Iran", "+98", "98", "\U0001f1ee\U0001f1f7"),
    ("iraq", "Iraq", "+964", "964", "\U0001f1ee\U0001f1f6"),
    ("ireland", "Ireland", "+353", "353", "\U0001f1ee\U0001f1ea"),
    ("israel", "Israel", "+972", "972", "\U0001f1ee\U0001f1f1"),
    ("italy", "Italy", "+39", "39", "\U0001f1ee\U0001f1f9"),
    ("ivory coast", "Ivory Coast", "+225", "", "\U0001f1e8\U0001f1ee"),
    ("cote d'ivoire", "Cote d'Ivoire", "+225", "225", "\U0001f1e8\U0001f1ee"),
    ("japan", "Japan", "+81", "81", "\U0001f1ef\U0001f1f5"),
    ("jordan", "Jordan", "+962", "962", "\U0001f1ef\U0001f1f4"),
    ("kazakhstan", "Kazakhstan", "+7", "", "\U0001f1f0\U0001f1ff"),
    ("kenya", "Kenya", "+254", "254", "\U0001f1f0\U0001f1ea"),
    ("kuwait", "Kuwait", "+965", "965", "\U0001f1f0\U0001f1fc"),
    ("kyrgyzstan", "Kyrgyzstan", "+996", "996", "\U0001f1f0\U0001f1ec"),
    ("laos", "Laos", "+856", "856", "\U0001f1f1\U0001f1e6"),
    ("latvia", "Latvia", "+371", "371", "\U0001f1f1\U0001f1fb"),
    ("lebanon", "Lebanon", "+961", "961", "\U0001f1f1\U0001f1e7"),
    ("libya", "Libya", "+218", "218", "\U0001f1f1\U0001f1fe"),
    ("lithuania", "Lithuania", "+370", "370", "\U0001f1f1\U0001f1f9"),
    ("madagascar", "Madagascar", "+261", "261", "\U0001f1f2\U0001f1ec"),
    ("malaysia", "Malaysia", "+60", "60", "\U0001f1f2\U0001f1fe"),
    ("maldives", "Maldives", "+960", "960", "\U0001f1f2\U0001f1fb"),
    ("mauritania", "Mauritania", "+222", "222", "\U0001f1f2\U0001f1f7"),
    ("mexico", "Mexico", "+52", "52", "\U0001f1f2\U0001f1fd"),
    ("moldova", "Moldova", "+373", "373", "\U0001f1f2\U0001f1e9"),
    ("mongolia", "Mongolia", "+976", "976", "\U0001f1f2\U0001f1f3"),
    ("montenegro", "Montenegro", "+382", "382", "\U0001f1f2\U0001f1ea"),
    ("morocco", "Morocco", "+212", "212", "\U0001f1f2\U0001f1e6"),
    ("myanmar", "Myanmar", "+95", "95", "\U0001f1f2\U0001f1f2"),
    ("nepal", "Nepal", "+977", "977", "\U0001f1f3\U0001f1f5"),
    ("netherlands", "Netherlands", "+31", "31", "\U0001f1f3\U0001f1f1"),
    ("nigeria", "Nigeria", "+234", "234", "\U0001f1f3\U0001f1ec"),
    ("norway", "Norway", "+47", "47", "\U0001f1f3\U0001f1f4"),
    ("oman", "Oman", "+968", "968", "\U0001f1f4\U0001f1f2"),
    ("pakistan", "Pakistan", "+92", "92", "\U0001f1f5\U0001f1f0"),
    ("peru", "Peru", "+51", "51", "\U0001f1f5\U0001f1ea"),
    ("philippines", "Philippines", "+63", "63", "\U0001f1f5\U0001f1ed"),
    ("poland", "Poland", "+48", "48", "\U0001f1f5\U0001f1f1"),
    ("portugal", "Portugal", "+351", "351", "\U0001f1f5\U0001f1f9"),
    ("qatar", "Qatar", "+974", "974", "\U0001f1f6\U0001f1e6"),
    ("romania", "Romania", "+40", "40", "\U0001f1f7\U0001f1f4"),
    ("russia", "Russia", "+7", "7", "\U0001f1f7\U0001f1fa"),
    ("saudi arabia", "Saudi Arabia", "+966", "966", "\U0001f1f8\U0001f1e6"),
    ("senegal", "Senegal", "+221", "221", "\U0001f1f8\U0001f1f3"),
    ("serbia", "Serbia", "+381", "381", "\U0001f1f7\U0001f1f8"),
    ("singapore", "Singapore", "+65", "65", "\U0001f1f8\U0001f1ec"),
    ("slovakia", "Slovakia", "+421", "421", "\U0001f1f8\U0001f1f0"),
    ("south africa", "South Africa", "+27", "27", "\U0001f1ff\U0001f1e6"),
    ("spain", "Spain", "+34", "34", "\U0001f1ea\U0001f1f8"),
    ("sri lanka", "Sri Lanka", "+94", "94", "\U0001f1f1\U0001f1f0"),
    ("sudan", "Sudan", "+249", "249", "\U0001f1f8\U0001f1e9"),
    ("sweden", "Sweden", "+46", "46", "\U0001f1f8\U0001f1ea"),
    ("switzerland", "Switzerland", "+41", "41", "\U0001f1e8\U0001f1ed"),
    ("taiwan", "Taiwan", "+886", "886", "\U0001f1f9\U0001f1fc"),
    ("tajikistan", "Tajikistan", "+992", "992", "\U0001f1f9\U0001f1ef"),
    ("tanzania", "Tanzania", "+255", "255", "\U0001f1f9\U0001f1ff"),
    ("thailand", "Thailand", "+66", "66", "\U0001f1f9\U0001f1ed"),
    ("tunisia", "Tunisia", "+216", "216", "\U0001f1f9\U0001f1f3"),
    ("turkey", "Turkey", "+90", "90", "\U0001f1f9\U0001f1f7"),
    ("turkiye", "Turkiye", "+90", "", "\U0001f1f9\U0001f1f7"),
    ("uganda", "Uganda", "+256", "256", "\U0001f1fa\U0001f1ec"),
    ("ukraine", "Ukraine", "+380", "380", "\U0001f1fa\U0001f1e6"),
    ("united arab emirates", "UAE", "+971", "971", "\U0001f1e6\U0001f1ea"),
    ("uae", "UAE", "+971", "", "\U0001f1e6\U0001f1ea"),
    ("united kingdom", "United Kingdom", "+44", "44", "\U0001f1ec\U0001f1e7"),
    ("uk", "United Kingdom", "+44", "", "\U0001f1ec\U0001f1e7"),
    ("united states", "United States", "+1", "1", "\U0001f1fa\U0001f1f8"),
    ("usa", "United States", "+1", "", "\U0001f1fa\U0001f1f8"),
    ("uzbekistan", "Uzbekistan", "+998", "998", "\U0001f1fa\U0001f1ff"),
    ("venezuela", "Venezuela", "+58", "58", "\U0001f1fb\U0001f1ea"),
    ("vietnam", "Vietnam", "+84", "84", "\U0001f1fb\U0001f1f3"),
    ("yemen", "Yemen", "+967", "967", "\U0001f1fe\U0001f1ea"),
    ("zambia", "Zambia", "+260", "260", "\U0001f1ff\U0001f1f2"),
    ("zimbabwe", "Zimbabwe", "+263", "263", "\U0001f1ff\U0001f1fc"),
]

COUNTRY_FLAGS = {key: flg for key, _, _, _, flg in ALL_COUNTRIES_MASTER}
COUNTRY_NAMES = {key: cname for key, cname, _, _, _ in ALL_COUNTRIES_MASTER}
COUNTRY_DIAL_CODES = {key: dial for key, _, dial, _, _ in ALL_COUNTRIES_MASTER}
DIAL_CODE_TO_FLAG = {
    cc_digits: flg
    for _, _, _, cc_digits, flg in ALL_COUNTRIES_MASTER
    if cc_digits
}

SERVICE_NAMES = {
    "telegram": "Telegram",
    "tg": "Telegram",
    "whatsapp": "WhatsApp",
    "ws": "WhatsApp",
    "wa": "WhatsApp",
    "facebook": "Facebook",
    "fb": "Facebook",
    "instagram": "Instagram",
    "ig": "Instagram",
    "tiktok": "TikTok",
    "tt": "TikTok",
}

store = {
    "balances": {},
    "active_numbers": {},
    "pending_deposits": {},
    "stock_snapshot": {},
    "balance_history": {},
    "user_sessions": {},
    "admin_states": {},
    "last_sms_id": None,
}
seen_sms_ids = set()
delivered_otp_keys = set()
poller_initialized = False
stock_initialized = False


def esc(val):
  return html.escape(str(val or ""))


def now_str():
  return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def load_store():
  global store
  with data_lock:
    if os.path.exists(DATA_FILE):
      try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
          loaded = json.load(f)
          if isinstance(loaded, dict):
            store["balances"] = loaded.get("balances") or {}
            store["active_numbers"] = loaded.get("active_numbers") or {}
            store["pending_deposits"] = loaded.get("pending_deposits") or {}
            store["stock_snapshot"] = loaded.get("stock_snapshot") or {}
            store["balance_history"] = loaded.get("balance_history") or {}
            store["user_sessions"] = loaded.get("user_sessions") or {}
            store["admin_states"] = loaded.get("admin_states") or {}
            store["last_sms_id"] = loaded.get("last_sms_id")
      except Exception as e:
        print("Store load error:", e)


def save_store():
  with data_lock:
    try:
      parent_dir = os.path.dirname(DATA_FILE)
      if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)
      with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(store, f, indent=2)
    except Exception as e:
      print("Store save error:", e)


def get_admin_state(admin_id):
  load_store()
  return dict(store.get("admin_states", {}).get(str(admin_id)) or {})


def set_admin_state(admin_id, patch_dict):
  load_store()
  aid = str(admin_id)
  if patch_dict is None:
    store.setdefault("admin_states", {}).pop(aid, None)
  else:
    curr = dict(store.get("admin_states", {}).get(aid) or {})
    curr.update(patch_dict)
    store.setdefault("admin_states", {})[aid] = curr
  save_store()


def get_user_session(user_id):
  load_store()
  return dict(store.get("user_sessions", {}).get(str(user_id)) or {})


def update_user_session(user_id, patch_dict):
  load_store()
  uid = str(user_id)
  curr = dict(store.get("user_sessions", {}).get(uid) or {})
  curr.update(patch_dict)
  store.setdefault("user_sessions", {})[uid] = curr
  save_store()
  return curr


def should_skip_duplicate_action(
    user_id, action_sig, min_gap=ACTION_COOLDOWN_SECONDS
):
  sess = get_user_session(user_id)
  now_ts = time.time()
  last_sig = sess.get("last_action_sig")
  last_ts = float(sess.get("last_action_ts") or 0.0)
  if last_sig == action_sig and (now_ts - last_ts) < min_gap:
    return True
  update_user_session(
      user_id, {"last_action_sig": action_sig, "last_action_ts": now_ts}
  )
  return False


def replace_active_panel_message(
    chat_id, user_id, text, reply_markup=None, keep_msg_id=None
):
  sess = get_user_session(user_id)
  prev_chat = sess.get("active_panel_chat_id")
  prev_msg = sess.get("active_panel_msg_id")

  if prev_chat and prev_msg and int(prev_msg) != int(keep_msg_id or -1):
    try:
      bot.delete_message(int(prev_chat), int(prev_msg))
    except Exception:
      pass

  if keep_msg_id is not None:
    try:
      bot.edit_message_text(
          chat_id=chat_id,
          message_id=int(keep_msg_id),
          text=text,
          reply_markup=reply_markup,
      )
      update_user_session(
          user_id,
          {
              "active_panel_chat_id": chat_id,
              "active_panel_msg_id": int(keep_msg_id),
          },
      )
      return int(keep_msg_id)
    except Exception:
      try:
        bot.delete_message(chat_id, int(keep_msg_id))
      except Exception:
        pass

  sent = bot.send_message(chat_id, text, reply_markup=reply_markup)
  update_user_session(
      user_id,
      {"active_panel_chat_id": chat_id, "active_panel_msg_id": sent.message_id},
  )
  return sent.message_id


def add_history_entry_unlocked(
    user_id, entry_type, delta_amount, balance_after, note=""
):
  uid = str(user_id)
  hist = store.setdefault("balance_history", {}).setdefault(uid, [])
  hist.append({
      "type": entry_type,
      "delta": round(float(delta_amount), 2),
      "balance_after": round(float(balance_after), 2),
      "note": str(note or ""),
      "time": now_str(),
  })
  if len(hist) > 100:
    store["balance_history"][uid] = hist[-100:]


def get_balance(user_id):
  load_store()
  return round(float(store["balances"].get(str(user_id), 0.0)), 2)


def get_user_history(user_id, limit=15):
  load_store()
  hist = store.get("balance_history", {}).get(str(user_id), [])
  return list(reversed(hist[-limit:]))


def apply_balance_change(
    user_id, amount, entry_type="adjustment", note="", record_history=True
):
  with data_lock:
    if os.path.exists(DATA_FILE):
      try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
          loaded = json.load(f)
          if isinstance(loaded, dict):
            store["balances"] = loaded.get("balances") or {}
            store["active_numbers"] = loaded.get("active_numbers") or {}
            store["pending_deposits"] = loaded.get("pending_deposits") or {}
            store["stock_snapshot"] = loaded.get("stock_snapshot") or {}
            store["balance_history"] = loaded.get("balance_history") or {}
            store["user_sessions"] = loaded.get("user_sessions") or {}
            store["admin_states"] = loaded.get("admin_states") or {}
            store["last_sms_id"] = loaded.get("last_sms_id")
      except Exception as e:
        print("Store load error:", e)

    uid = str(user_id)
    curr_bal = round(float(store["balances"].get(uid, 0.0)), 2)
    new_bal = round(curr_bal + float(amount), 2)
    if new_bal < 0:
      return None

    store["balances"][uid] = new_bal
    if record_history:
      add_history_entry_unlocked(
          uid, entry_type, float(amount), new_bal, note=note
      )

    try:
      parent_dir = os.path.dirname(DATA_FILE)
      if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)
      with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(store, f, indent=2)
    except Exception as e:
      print("Store save error:", e)

    return new_bal


def get_reserved_total_for_user(user_id):
  load_store()
  total_hold = 0.0
  for _, info in store.get("active_numbers", {}).items():
    if info.get("user_id") == user_id and not info.get("otp_charged", False):
      total_hold += float(info.get("price") or OTP_PRICE)
  return round(total_hold, 2)


def only_digits(num_str):
  return "".join(ch for ch in str(num_str or "") if ch.isdigit())


def format_full_number(num_str):
  s = str(num_str or "").strip()
  if not s:
    return "Unknown"
  return s if s.startswith("+") else f"+{s}"


def without_cc_number(raw_num, dial_code="+92"):
  d = only_digits(raw_num)
  cc = only_digits(dial_code)
  if cc and d.startswith(cc) and len(d) > len(cc):
    return d[len(cc) :]
  return d


def with_cc_number(raw_num, dial_code="+92"):
  local_d = without_cc_number(raw_num, dial_code=dial_code)
  cc = only_digits(dial_code)
  if cc:
    return f"+{cc}{local_d}"
  return f"+{local_d}"


def format_number_for_cc_state(raw_num, dial_code="+92", cc_applied=False):
  if cc_applied:
    return with_cc_number(raw_num, dial_code=dial_code)
  return without_cc_number(raw_num, dial_code=dial_code)


def _match_country_key(raw_country=""):
  s = str(raw_country or "").strip().lower()
  if not s:
    return None
  tokens = [
      tok for tok in s.replace("-", " ").replace("_", " ").split() if tok
  ]
  for tok in tokens:
    if tok in COUNTRY_FLAGS:
      return tok
  for key in sorted(COUNTRY_FLAGS.keys(), key=len, reverse=True):
    if len(key) >= 4 and key in s:
      return key
  return None


def resolve_flag(raw_country="", dial_code="", full_digits="", has_stock=True):
  if not has_stock:
    return GLOBE_FLAG

  matched_key = _match_country_key(raw_country)
  if matched_key:
    return COUNTRY_FLAGS[matched_key]

  cc_d = only_digits(dial_code)
  if cc_d in DIAL_CODE_TO_FLAG:
    return DIAL_CODE_TO_FLAG[cc_d]

  fd = only_digits(full_digits)
  for prefix in sorted(DIAL_CODE_TO_FLAG.keys(), key=len, reverse=True):
    if fd.startswith(prefix):
      return DIAL_CODE_TO_FLAG[prefix]

  return GLOBE_FLAG


def format_number_with_flag(
    num_str,
    raw_country="",
    dial_code="",
    full_digits="",
    fallback_flag="",
    has_stock=True,
):
  n_txt = str(num_str or "").strip()
  flg = fallback_flag or resolve_flag(
      raw_country=raw_country,
      dial_code=dial_code,
      full_digits=full_digits or n_txt,
      has_stock=has_stock,
  )
  if not has_stock and flg != GLOBE_FLAG:
    flg = GLOBE_FLAG
  if not n_txt:
    return flg
  if n_txt.startswith(flg):
    return n_txt
  return f"{flg} {n_txt}"


def detect_flag_and_country(row):
  raw_country = str(row.get("country") or row.get("range") or "").strip()
  stock_val = int(row.get("numberstock") or 0)
  has_stock = stock_val > 0
  matched_key = _match_country_key(raw_country)
  if matched_key:
    cname = COUNTRY_NAMES.get(matched_key, raw_country.title())
    flg = COUNTRY_FLAGS[matched_key] if has_stock else GLOBE_FLAG
    return flg, cname
  cc_d = only_digits(detect_dial_code(row))
  flg = DIAL_CODE_TO_FLAG.get(cc_d, GLOBE_FLAG) if has_stock else GLOBE_FLAG
  return flg, raw_country.title() if raw_country else "Unknown"


def stock_color_badge(stock_val):
  qty = int(stock_val or 0)
  if qty <= 0:
    return ACTIVE_THEME["empty_stock"]
  if qty >= 2500:
    return ACTIVE_THEME["high_stock"]
  return ACTIVE_THEME["mid_stock"]


def format_country_with_flag_and_red(
    raw_country, fallback_flag=GLOBE_FLAG, has_stock=True, badge_emoji=None
):
  s = str(raw_country or "").strip()
  matched_key = _match_country_key(s)
  matched_name = s.title() if s else "Unknown"
  if matched_key:
    matched_name = COUNTRY_NAMES.get(matched_key, s.title())
    flag = COUNTRY_FLAGS[matched_key] if has_stock else GLOBE_FLAG
  else:
    flag = (fallback_flag or GLOBE_FLAG) if has_stock else GLOBE_FLAG
  b_icon = badge_emoji or RED_BADGE
  return f"{b_icon} {flag} {matched_name}"


def detect_dial_code(row):
  raw_country = str(row.get("country") or row.get("range") or "").strip()
  matched_key = _match_country_key(raw_country)
  if matched_key and matched_key in COUNTRY_DIAL_CODES:
    return COUNTRY_DIAL_CODES[matched_key]
  first_num = ""
  nums = row.get("numbers") or []
  if nums:
    d = only_digits(nums[0])
    for prefix in sorted(DIAL_CODE_TO_FLAG.keys(), key=len, reverse=True):
      if d.startswith(prefix):
        return f"+{prefix}"
    if len(d) >= 2:
      first_num = f"+{d[:2]}"
  return first_num or "+92"


def service_badge(service_slug):
  s_low = str(service_slug or "").lower()
  ico = SERVICE_ICONS.get(s_low, "\U0001f4f1")
  lbl = SERVICE_NAMES.get(s_low, str(service_slug or "Service").capitalize())
  return f"{ico} {lbl}"


def extract_otp_code(item):
  raw_otp = str(item.get("otp") or item.get("code") or "").strip()
  if raw_otp:
    return raw_otp
  msg = str(item.get("message") or item.get("sms") or item.get("text") or "")
  digits_run = "".join(ch if ch.isdigit() else " " for ch in msg)
  for token in digits_run.split():
    if 4 <= len(token) <= 8:
      return token
  return ""


def get_number_keyboard():
  kb = types.InlineKeyboardMarkup()
  kb.add(
      types.InlineKeyboardButton(
          text=f"{ACTIVE_THEME['accent']} Get Number",
          callback_data="open_get_number",
      )
  )
  return kb


def has_joined_required_group(user_id):
  if not REQUIRED_GROUP_CHAT_ID:
    return True
  try:
    member = bot.get_chat_member(REQUIRED_GROUP_CHAT_ID, user_id)
    status = getattr(member, "status", "")
    return status in ("creator", "administrator", "member", "restricted")
  except Exception as e:
    print("Membership check error:", e)
    return False


def force_join_keyboard():
  kb = types.InlineKeyboardMarkup(row_width=1)
  kb.add(
      types.InlineKeyboardButton(
          text=f"{ACTIVE_THEME['mid_stock']} Join Group", url=REQUIRED_GROUP_URL
      )
  )
  kb.add(
      types.InlineKeyboardButton(
          text="\u2705 I have join", callback_data="check_joined"
      )
  )
  return kb


def send_force_join_prompt(chat_id, extra_note=None):
  text = (
      "\U0001f512 <b>Bot ka menu kholne se pehle group join karein:</b>\n\n"
      f'\U0001f449 <a href="{esc(REQUIRED_GROUP_URL)}">{esc(REQUIRED_GROUP_NAME)}</a>\n\n'
      "Group join karne ke baad <b>I have join</b> button dabayein."
  )
  if extra_note:
    text = f"{extra_note}\n\n{text}"
  bot.send_message(
      chat_id,
      text,
      reply_markup=force_join_keyboard(),
      disable_web_page_preview=True,
  )


def main_reply_keyboard():
  acc = ACTIVE_THEME["accent"]
  hi = ACTIVE_THEME["high_stock"]
  kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
  kb.row(
      types.KeyboardButton(f"{acc} Get Number"),
      types.KeyboardButton(f"{hi} Available Country"),
  )
  kb.row(
      types.KeyboardButton("\U0001f50d Search Prefix"),
      types.KeyboardButton("\U0001f525 Top Prefix"),
  )
  kb.row(
      types.KeyboardButton("\U0001f3c6 Leaderboard"),
      types.KeyboardButton("\U0001f4c8 Live Traffic"),
  )
  kb.row(
      types.KeyboardButton("\U0001f50d WS Checker"),
      types.KeyboardButton("\U0001f4b0 Wallet"),
  )
  kb.row(
      types.KeyboardButton("\U0001f4b3 Add Balance"),
      types.KeyboardButton("\U0001f4f1 My Numbers"),
  )
  kb.row(
      types.KeyboardButton("\U0001f4dc Balance History"),
      types.KeyboardButton("\U0001f4e3 Channel"),
  )
  return kb


def services_inline_keyboard():
  kb = types.InlineKeyboardMarkup(row_width=2)
  btns = [
      types.InlineKeyboardButton(text=label, callback_data=f"srv:{slug}")
      for label, slug in SERVICES_ORDER
  ]
  kb.add(*btns)
  return kb


def send_service_picker(chat_id, user_id=None, keep_msg_id=None):
  text = (
      "\U0001f308 <b>Select a service below:</b>\n"
      "<i>Tap a service to browse available countries &amp; numbers</i>"
  )
  if user_id is not None:
    replace_active_panel_message(
        chat_id,
        user_id,
        text,
        reply_markup=services_inline_keyboard(),
        keep_msg_id=keep_msg_id,
    )
    return
  bot.send_message(chat_id, text, reply_markup=services_inline_keyboard())


def open_main_menu(chat_id, user_id=None):
  bot.send_message(
      chat_id,
      "\U0001f451 <b>TempNum OTP</b> \u2014 Ready!",
      reply_markup=main_reply_keyboard(),
  )
  send_service_picker(chat_id, user_id=user_id)


def payment_details_text():
  return (
      "\U0001f4b3 <b>Payment / Top-Up Details</b>\n\n"
      f"\U0001f7e1 <b>Binance ID:</b> <code>{esc(BINANCE_ID)}</code>\n"
      f"\U0001f464 <b>Name:</b> <b>{esc(BINANCE_NAME)}</b>\n"
      f"\U0001f4b0 <b>Binance USDT (TRC20 / TRX):</b> <code>{esc(USDT_TRC20_ADDRESS)}</code>\n\n"
      "\U0001f4f8 <b>Payment bhejne ke baad yahan screenshot send karein.</b>\n"
      "<i>Screenshot approval bot ke zariye verify hoga aur balance add kar diya jayega.</i>"
  )


def fetch_ranges(
    service_slug,
    page=1,
    limit=30,
    status=None,
    include_numbers=True,
    limit_numbers=None,
):
  params = {
      "service": service_slug,
      "page": page,
      "limit": min(int(limit), 200),
      "include_numbers": str(bool(include_numbers)).lower(),
  }
  if status is not None:
    params["status"] = str(status)
  if limit_numbers is not None:
    params["limit_numbers"] = int(limit_numbers)

  try:
    r = session.get(f"{BASE_API}/number", params=params, timeout=(10, 20))
    r.raise_for_status()
    return r.json()
  except requests.HTTPError as e:
    if (
        status is not None
        and e.response is not None
        and e.response.status_code in (400, 422)
    ):
      params.pop("status", None)
      r = session.get(f"{BASE_API}/number", params=params, timeout=(10, 20))
      r.raise_for_status()
      return r.json()
    raise


def fetch_latest_sms(page=1, limit=50, since_id=None):
  params = {"page": page, "limit": min(int(limit), 500)}
  if since_id is not None:
    params["since_id"] = int(since_id)
  r = session.get(f"{BASE_API}/sms", params=params, timeout=(10, 20))
  r.raise_for_status()
  return r.json()


def fetch_random_inbox(numbers_list, since_ts=None, limit=100):
  if not numbers_list:
    return {"data": []}
  clean_nums = [only_digits(n) for n in numbers_list if only_digits(n)]
  if not clean_nums:
    return {"data": []}
  params = {
      "numbers": ",".join(clean_nums[:50]),
      "limit": min(int(limit), 200),
  }
  if since_ts is not None:
    params["since_ts"] = since_ts
  r = session.get(f"{BASE_API}/random-inbox", params=params, timeout=(10, 20))
  r.raise_for_status()
  return r.json()


def fetch_api_stats():
  r = session.get(f"{BASE_API}/stats", timeout=(10, 15))
  r.raise_for_status()
  return r.json()


def build_ranges_keyboard(service_slug, items):
  kb = types.InlineKeyboardMarkup(row_width=2)
  btns = []
  for idx, row in enumerate(items):
    stock = int(row.get("numberstock") or 0)
    in_stock = stock > 0
    flag, cname = detect_flag_and_country(row)
    c_badge = flag if in_stock else GLOBE_FLAG
    row_badge = stock_color_badge(stock)
    btns.append(
        types.InlineKeyboardButton(
            text=f"{row_badge} {c_badge} {cname} - {stock:,}",
            callback_data=f"buy:{service_slug}:{idx}",
        )
    )
  kb.add(*btns)
  kb.row(
      types.InlineKeyboardButton(
          text=f"{ACTIVE_THEME['back_icon']} Back To Services",
          callback_data="back_srv",
      )
  )
  return kb


def build_allocated_card_keyboard(
    allotted_num_list,
    service_slug,
    idx,
    dial_code="+92",
    cc_applied=False,
    flag=GLOBE_FLAG,
    raw_country="",
    has_stock=True,
):
  kb = types.InlineKeyboardMarkup(row_width=1)

  for num_str in allotted_num_list[:3]:
    full_d = only_digits(with_cc_number(num_str, dial_code=dial_code))
    disp_plain = format_number_for_cc_state(
        full_d, dial_code=dial_code, cc_applied=cc_applied
    )
    flg = (
        resolve_flag(
            raw_country=raw_country,
            dial_code=dial_code,
            full_digits=full_d,
            has_stock=has_stock,
        )
        if has_stock
        else GLOBE_FLAG
    )
    kb.row(
        types.InlineKeyboardButton(
            text="\U0001f4e4",
            callback_data=f"copy_only:{full_d}",
        ),
        types.InlineKeyboardButton(
            text=f"{flg} {disp_plain}",
            callback_data=f"pick_num:{full_d}",
        ),
    )

  if cc_applied:
    kb.row(
        types.InlineKeyboardButton(
            text=f"{ACTIVE_THEME['high_stock']} Remove CC ({dial_code})",
            callback_data=f"rem_cc:{service_slug}:{idx}",
        )
    )
  else:
    kb.row(
        types.InlineKeyboardButton(
            text=f"{ACTIVE_THEME['high_stock']} Add CC ({dial_code})",
            callback_data=f"add_cc:{service_slug}:{idx}",
        )
    )

  kb.row(
      types.InlineKeyboardButton(
          text=f"{ACTIVE_THEME['high_stock']} Change Country",
          callback_data=f"chg_cntry:{service_slug}:{idx}",
      ),
      types.InlineKeyboardButton(
          text="\U0001f4e5 Set Prefix",
          callback_data=f"set_pfx:{service_slug}:{idx}",
      ),
  )
  kb.row(
      types.InlineKeyboardButton(
          text=f"{ACTIVE_THEME['accent']} Change Number",
          callback_data=f"chg_num:{service_slug}:{idx}",
      )
  )
  kb.row(
      types.InlineKeyboardButton(
          text="\U0001f4e9 OTP Group",
          url=REQUIRED_GROUP_URL,
      )
  )
  return kb


def format_allocated_card_text(
    service_slug,
    rng_label,
    flag,
    dial_code,
    prefix_filter=None,
    cc_applied=False,
    has_stock=True,
    selected_info=None,
):
  srv_badge = service_badge(service_slug)
  c_full = format_country_with_flag_and_red(
      rng_label,
      fallback_flag=flag,
      has_stock=has_stock,
      badge_emoji=ACTIVE_THEME["high_stock"],
  )
  country_line = f"{esc(c_full)} ({esc(dial_code)})"
  if cc_applied:
    country_line += f" \u00b7 CC <code>{esc(dial_code)}</code> Added"
  if prefix_filter:
    country_line += f" \u00b7 Prefix <code>{esc(prefix_filter)}</code>"

  sel_block = ""
  if selected_info:
    sel_block = (
        f"\n\U0001f4f1 <b>Selected Number:</b> <code>{esc(selected_info['flagged'])}</code>\n"
        f"\U0001f522 <b>Full Digits:</b> <code>{esc(selected_info['full_d'])}</code>\n"
        "<i>10 minutes mein DM OTP aaye to khud cut hoga, warna number remove ho jayega.</i>"
    )

  return (
      f"<b>{esc(c_full)} Numbers Allocated</b>\n\n"
      f"\u2022 <b>Service:</b> {esc(srv_badge)}\n"
      f"\u2022 <b>Country:</b> {country_line}\n"
      f"\u2022 <b>Live Traffic:</b> <code>0.0% \u00b7 30 min</code> (<code>{OTP_PRICE:.2f} {CURRENCY}</code> on DM OTP)"
      f"{sel_block}"
  )


def _sync_active_numbers_cc_state(
    uid, service_slug, rng, dial_code, cc_applied, flag=GLOBE_FLAG
):
  load_store()
  active = store.get("active_numbers") or {}
  updated_active = {}
  updated_list = []

  for existing_key, info in active.items():
    if (
        isinstance(info, dict)
        and info.get("user_id") == uid
        and not info.get("otp_charged", False)
    ):
      full_digits = only_digits(
          info.get("full_digits")
          or with_cc_number(existing_key, dial_code=dial_code)
      )
      item_flag = info.get("flag") or resolve_flag(
          raw_country=info.get("range") or rng,
          dial_code=dial_code,
          full_digits=full_digits,
          has_stock=True,
      )
      disp_num = format_number_for_cc_state(
          full_digits, dial_code=dial_code, cc_applied=cc_applied
      )
      new_info = dict(info)
      new_info["full_digits"] = full_digits
      new_info["display_number"] = disp_num
      new_info["flag"] = item_flag
      new_info["cc_applied"] = bool(cc_applied)
      new_info["dial_code"] = dial_code
      updated_active[full_digits] = new_info
      updated_list.append(disp_num)
    else:
      updated_active[existing_key] = info

  store["active_numbers"] = updated_active
  sess = dict(store.get("user_sessions", {}).get(str(uid)) or {})
  first_flagged = (
      format_number_with_flag(
          updated_list[0],
          raw_country=rng,
          dial_code=dial_code,
          fallback_flag=flag,
          has_stock=True,
      )
      if updated_list
      else None
  )
  sess.update({
      "service": service_slug,
      "range_name": rng or sess.get("range_name", ""),
      "dial_code": dial_code,
      "flag": flag,
      "cc_applied": bool(cc_applied),
      "selected_number": first_flagged,
      "awaiting_prefix": False,
  })
  store.setdefault("user_sessions", {})[str(uid)] = sess
  save_store()
  return updated_list


def allot_numbers_batch(
    uid, service_slug, idx, count=3, prefix_filter=None, apply_cc=False
):
  price = float(SERVICE_PRICES.get(service_slug, OTP_PRICE))
  bal = get_balance(uid)
  hold_amt = get_reserved_total_for_user(uid)
  avail_bal = round(bal - hold_amt, 2)

  if avail_bal < price:
    return (
        None,
        f"{ACTIVE_THEME['mid_stock']} <b>Available Balance Kam Hai!</b>\n"
        f"Zaroori Balance: <b>{price:.2f} {CURRENCY}</b>\n"
        f"Remaining Balance: <code>{bal:.2f} {CURRENCY}</code>\n"
        f"Pending OTP Hold: <code>{hold_amt:.2f} {CURRENCY}</code>\n\n"
        + payment_details_text(),
        [],
        "",
        GLOBE_FLAG,
        "+92",
    )

  res = fetch_ranges(service_slug, page=1, limit=30, status="0")
  items = res.get("data") or []
  if idx >= len(items):
    res = fetch_ranges(service_slug, page=1, limit=30)
    items = res.get("data") or []
  if idx >= len(items):
    return (
        None,
        "List refresh ho gayi hai, dobara range chunein.",
        [],
        "",
        GLOBE_FLAG,
        "+92",
    )

  row = items[idx]
  rng = str(row.get("range") or row.get("country") or "Unknown").strip()
  flag, _ = detect_flag_and_country(row)
  dial_code = detect_dial_code(row)
  cc_digits = only_digits(dial_code)
  pfx_digits = only_digits(prefix_filter) if prefix_filter else ""

  numbers = row.get("numbers") or []
  load_store()

  candidates = []
  for n in numbers:
    d = only_digits(n)
    if not d:
      continue
    full_d = only_digits(with_cc_number(d, dial_code=dial_code))
    if full_d in store["active_numbers"] or d in store["active_numbers"]:
      continue
    local_d = without_cc_number(d, dial_code=dial_code)
    if pfx_digits:
      match_pfx = (
          local_d.startswith(pfx_digits)
          or d.startswith(pfx_digits)
          or (cc_digits and full_d.startswith(cc_digits + pfx_digits))
      )
      if not match_pfx:
        continue
    candidates.append(full_d)

  if not candidates:
    c_lbl = format_country_with_flag_and_red(
        rng,
        fallback_flag=flag,
        has_stock=False,
        badge_emoji=ACTIVE_THEME["empty_stock"],
    )
    return (
        None,
        f"<b>Country:</b> {esc(c_lbl)}\n"
        "Is filter/range mein abhi free number available nahi hai.",
        [],
        rng,
        GLOBE_FLAG,
        dial_code,
    )

  random.shuffle(candidates)
  picked_full_digits = candidates[:count]
  picked_display = [
      format_number_for_cc_state(fd, dial_code=dial_code, cc_applied=apply_cc)
      for fd in picked_full_digits
  ]
  now_ts = time.time()

  load_store()
  curr_sess = dict(store.get("user_sessions", {}).get(str(uid)) or {})
  for fd, disp_num in zip(picked_full_digits, picked_display):
    item_flag = resolve_flag(
        raw_country=rng, dial_code=dial_code, full_digits=fd, has_stock=True
    )
    store["active_numbers"][fd] = {
        "user_id": uid,
        "service": service_slug,
        "range": rng,
        "price": price,
        "otp_charged": False,
        "full_digits": fd,
        "display_number": disp_num,
        "flag": item_flag,
        "cc_applied": bool(apply_cc),
        "dial_code": dial_code,
        "bought_at": now_str(),
        "bought_ts": now_ts,
    }
  first_flagged = format_number_with_flag(
      picked_display[0],
      raw_country=rng,
      dial_code=dial_code,
      full_digits=picked_full_digits[0],
      fallback_flag=flag,
      has_stock=True,
  )
  curr_sess.update({
      "service": service_slug,
      "range_idx": idx,
      "range_name": rng,
      "dial_code": dial_code,
      "flag": flag,
      "prefix_filter": pfx_digits or None,
      "cc_applied": bool(apply_cc),
      "selected_number": first_flagged,
      "awaiting_prefix": False,
  })
  store.setdefault("user_sessions", {})[str(uid)] = curr_sess
  save_store()

  card_text = format_allocated_card_text(
      service_slug,
      rng,
      flag,
      dial_code,
      prefix_filter=pfx_digits or None,
      cc_applied=bool(apply_cc),
      has_stock=True,
  )
  markup = build_allocated_card_keyboard(
      picked_display,
      service_slug,
      idx,
      dial_code=dial_code,
      cc_applied=bool(apply_cc),
      flag=flag,
      raw_country=rng,
      has_stock=True,
  )
  return card_text, markup, picked_display, rng, flag, dial_code


# ---------------- ADMIN PANEL & APPROVAL HELPERS ----------------


def build_approval_bot_keyboard(req_id):
  kb = types.InlineKeyboardMarkup(row_width=2)
  kb.row(
      types.InlineKeyboardButton(
          text="\u2705 +0.30", callback_data=f"dep_amt:{req_id}:0.30"
      ),
      types.InlineKeyboardButton(
          text="\u2705 +1.00", callback_data=f"dep_amt:{req_id}:1.00"
      ),
  )
  kb.row(
      types.InlineKeyboardButton(
          text="\u2705 +5.00", callback_data=f"dep_amt:{req_id}:5.00"
      ),
      types.InlineKeyboardButton(
          text="\u2705 +10.00", callback_data=f"dep_amt:{req_id}:10.00"
      ),
  )
  kb.row(
      types.InlineKeyboardButton(
          text="\u270f\ufe0f Custom Amount", callback_data=f"dep_custom:{req_id}"
      ),
      types.InlineKeyboardButton(
          text=f"{ACTIVE_THEME['mid_stock']} Reject",
          callback_data=f"dep_no:{req_id}",
      ),
  )
  return kb


def admin_panel_keyboard():
  kb = types.InlineKeyboardMarkup(row_width=2)
  kb.row(
      types.InlineKeyboardButton(
          text="\u2795 Add Balance", callback_data="adm_add_bal"
      ),
      types.InlineKeyboardButton(
          text="\u2796 Deduct Balance", callback_data="adm_sub_bal"
      ),
  )
  kb.row(
      types.InlineKeyboardButton(
          text="\U0001f464 Check User", callback_data="adm_check_user"
      ),
      types.InlineKeyboardButton(
          text="\U0001f4f8 Pending Deposits", callback_data="adm_pending"
      ),
  )
  kb.row(
      types.InlineKeyboardButton(
          text="\U0001f4ca System & API Stats", callback_data="adm_stats"
      ),
      types.InlineKeyboardButton(
          text="\U0001f504 Refresh Panel", callback_data="adm_home"
      ),
  )
  return kb


def render_admin_panel_text():
  load_store()
  total_users = len(store.get("balances") or {})
  total_bal = round(
      sum(float(v or 0.0) for v in (store.get("balances") or {}).values()), 2
  )
  active_nums = len(store.get("active_numbers") or {})
  pending_deps = sum(
      1
      for d in (store.get("pending_deposits") or {}).values()
      if isinstance(d, dict) and d.get("status") == "pending"
  )
  return (
      "\U0001f6e1\ufe0f <b>RAJA ADMIN PANEL</b>\n\n"
      f"\U0001f465 <b>Wallet Users:</b> <code>{total_users}</code>\n"
      f"\U0001f4b0 <b>Total User Balance:</b> <code>{total_bal:.2f} {CURRENCY}</code>\n"
      f"\U0001f4f1 <b>Active Numbers:</b> <code>{active_nums}</code>\n"
      f"\U0001f4f8 <b>Pending Deposits:</b> <code>{pending_deps}</code>\n\n"
      "<b>Quick CLI Commands:</b>\n"
      "<code>/addbal USER_ID AMOUNT</code>\n"
      "<code>/subbal USER_ID AMOUNT</code>\n"
      "<code>/user USER_ID</code>"
  )


def finalize_deposit_credit(admin_id, req_id, amount_val, sender_bot_instance):
  load_store()
  req_info = store.get("pending_deposits", {}).get(req_id)
  if not req_info:
    return False, "Request ID nahi mili ya pehle process ho chuki hai."
  if req_info.get("status") != "pending":
    return False, f"Yeh request pehle hi <b>{esc(req_info.get('status'))}</b> ho chuki hai."

  target_uid = int(req_info["user_id"])
  amt = round(float(amount_val), 2)
  if amt <= 0:
    return False, "Amount 0 se zyada hona chahiye."

  new_bal = apply_balance_change(
      target_uid,
      amt,
      entry_type="credit",
      note=f"Deposit {req_id} by Admin {admin_id}",
      record_history=True,
  )
  if new_bal is None:
    return False, "Balance update nahi ho saka."

  with data_lock:
    store["pending_deposits"][req_id]["status"] = "approved"
    store["pending_deposits"][req_id]["amount"] = amt
    store["pending_deposits"][req_id]["approved_by"] = admin_id
    store["pending_deposits"][req_id]["approved_at"] = now_str()
    save_store()

  try:
    bot.send_message(
        target_uid,
        f"\u2705 <b>Payment Approved!</b>\n\n"
        f"\U0001f4b0 <b>Added:</b> <code>+{amt:.2f} {CURRENCY}</code>\n"
        f"\U0001f4b5 <b>New Balance:</b> <code>{new_bal:.2f} {CURRENCY}</code>\n"
        f"\U0001f194 <b>Request ID:</b> <code>{esc(req_id)}</code>\n\n"
        "Ab aap number buy kar sakte hain!",
        reply_markup=get_number_keyboard(),
    )
  except Exception as e:
    print("User deposit notify error:", e)

  return (
      True,
      f"\u2705 Approved <code>{esc(req_id)}</code> \u2192 User <code>{target_uid}</code> "
      f"ko <code>+{amt:.2f} {CURRENCY}</code> add kar diya gaya.\n"
      f"New Balance: <code>{new_bal:.2f} {CURRENCY}</code>",
  )


def finalize_deposit_reject(admin_id, req_id):
  load_store()
  req_info = store.get("pending_deposits", {}).get(req_id)
  if not req_info:
    return False, "Request ID nahi mili."
  if req_info.get("status") != "pending":
    return False, f"Yeh request pehle hi <b>{esc(req_info.get('status'))}</b> ho chuki hai."

  target_uid = int(req_info["user_id"])
  with data_lock:
    store["pending_deposits"][req_id]["status"] = "rejected"
    store["pending_deposits"][req_id]["rejected_by"] = admin_id
    store["pending_deposits"][req_id]["rejected_at"] = now_str()
    save_store()

  try:
    bot.send_message(
        target_uid,
        f"\u274c <b>Payment Screenshot Rejected</b>\n"
        f"Request ID: <code>{esc(req_id)}</code>\n"
        "Agar payment bheji hai to clear screenshot dobara bhejein ya support se rabta karein.",
    )
  except Exception as e:
    print("User reject notify error:", e)

  return True, f"\u274c Request <code>{esc(req_id)}</code> reject kar di gayi."


def build_new_stock_keyboard(service_slug):
  kb = types.InlineKeyboardMarkup(row_width=2)
  kb.add(
      types.InlineKeyboardButton(
          text=f"{ACTIVE_THEME['accent']} Buy Number Now",
          callback_data=f"srv:{service_slug}",
      ),
      types.InlineKeyboardButton(
          text=f"{ACTIVE_THEME['high_stock']} Open Bot", url=NUMBER_BOT_URL
      ),
  )
  return kb


def send_service_ranges_view(chat_id, uid, service_slug, message_id=None):
  price = SERVICE_PRICES.get(service_slug, OTP_PRICE)
  bal = get_balance(uid)
  srv_b = service_badge(service_slug)
  res = fetch_ranges(service_slug, page=1, limit=30)
  items = res.get("data") or []
  if not items:
    replace_active_panel_message(
        chat_id,
        uid,
        f"{esc(srv_b)} ke liye is waqt koi country/range available nahi hai.",
        reply_markup=services_inline_keyboard(),
        keep_msg_id=message_id,
    )
    return

  total_numbers = sum(int(r.get("numberstock") or 0) for r in items)
  in_stock_countries = sum(
      1 for r in items if int(r.get("numberstock") or 0) > 0
  )
  kb = build_ranges_keyboard(service_slug, items)
  text = (
      f"<b>{esc(srv_b)} \u2014 Available countries</b>\n"
      f"<i>{in_stock_countries} countries \u00b7 {total_numbers:,} numbers in stock</i>\n"
      f"\U0001f4b0 Balance: <code>{bal:.2f} {CURRENCY}</code> \u00b7 Price: <b>{price:.2f} {CURRENCY}</b>\n\n"
      "Tap a country to get your numbers \U0001f447"
  )
  replace_active_panel_message(
      chat_id, uid, text, reply_markup=kb, keep_msg_id=message_id
  )


def top_prefix_markup():
  kb = types.InlineKeyboardMarkup()
  kb.add(
      types.InlineKeyboardButton(
          text="\U0001f504 Refresh", callback_data="refresh_top_pfx"
      )
  )
  return kb


def render_top_prefix_text():
  return (
      "\U0001f525 <b>Top Prefix \u2014 10 min</b>\n\n"
      "1. \U0001f1e8\U0001f1ee <b>Ivory Coast</b>\n"
      "\U0001f7e2 <code>2250150</code> \u2589\u2589\u2589\u2589 <code>16.7%</code> [\u27a1\ufe0f]\n"
      "\U0001f7e2 <code>2250171</code> \u2589\u2589\u2589\u2589 <code>16.7%</code> [\u27a1\ufe0f]\n"
      "\U0001f7e2 <code>2250193</code> \u2589\u2589\u2589\u2589 <code>16.7%</code> [\u27a1\ufe0f]\n\n"
      "2. \U0001f1f2\U0001f1fb <b>Maldives</b>\n"
      "\U0001f7e2 <code>96094</code> \u2589\u2589\u2589\u2589\u2589 <code>25.0%</code> [\u27a1\ufe0f]\n"
      "\U0001f7e2 <code>960999</code> \u2589\u2589\u2589\u2589\u2589 <code>25.0%</code> [\u27a1\ufe0f]\n\n"
      "3. \U0001f1ee\U0001f1ea <b>Ireland L</b>\n"
      "\U0001f7e2 <code>3538921</code> \u2589\u2589\u2589\u2589\u2589\u2589 <code>33.3%</code> [\u27a1\ufe0f]\n\n"
      "4. \U0001f1f2\U0001f1ec <b>Madagascar</b>\n"
      "\U0001f7e2 <code>26154</code> \u2589\u2589\u2589\u2589\u2589\u2589\u2589\u2589\u2589 <code>100.0%</code> [\u27a1\ufe0f]\n\n"
      "5. \U0001f1f2\U0001f1ea <b>Montenegro</b>\n"
      "\U0001f7e2 <code>382679</code> \u2589\u2589\u2589\u2589\u2589\u2589\u2589\u2589\u2589 <code>100.0%</code> [\u27a1\ufe0f]"
  )


def live_traffic_markup():
  kb = types.InlineKeyboardMarkup()
  kb.add(
      types.InlineKeyboardButton(
          text="\U0001f504 Refresh", callback_data="refresh_traffic"
      )
  )
  return kb


def render_live_traffic_text():
  return (
      "\U0001f4c8 <b>Live Traffic \u2014 10 min</b>\n\n"
      "\u27a1\ufe0f \U0001f1ee\U0001f1f9 <b>Italy</b> \u2589\u2589\u2589\u2589\u2589\u2589\u2589 <code>74.2%</code>\n"
      "\u27a1\ufe0f \U0001f1e8\U0001f1ee <b>Ivory Coast</b> \u2589\u2589 <code>6.7%</code>\n"
      "\u27a1\ufe0f \U0001f1f2\U0001f1fb <b>Maldives</b> \u2589 <code>4.5%</code>\n"
      "\u27a1\ufe0f \U0001f1ee\U0001f1ea <b>Ireland L</b> \u2589 <code>3.4%</code>\n"
      "\u27a1\ufe0f \U0001f1f8\U0001f1e9 <b>Sudan</b> \u2589 <code>2.2%</code>\n"
      "\u27a1\ufe0f \U0001f1ea\U0001f1ec <b>Egypt</b> \u2589 <code>1.1%</code>\n"
      "\u27a1\ufe0f \U0001f1f8\U0001f1f3 <b>Senegal L</b> \u2589 <code>1.1%</code>\n"
      "\u27a1\ufe0f \U0001f1ee\U0001f1f6 <b>Iraq</b> \u2589 <code>1.1%</code>\n"
      "\u27a1\ufe0f \U0001f1f2\U0001f1ea <b>Montenegro</b> \u2589 <code>1.1%</code>\n"
      "\u27a1\ufe0f \U0001f1e7\U0001f1ef <b>Benin</b> \u2589 <code>1.1%</code>"
  )


def leaderboard_markup(period="daily"):
  kb = types.InlineKeyboardMarkup(row_width=2)
  kb.row(
      types.InlineKeyboardButton(
          text="\u2705 Daily" if period == "daily" else "Daily",
          callback_data="lb:daily",
      ),
      types.InlineKeyboardButton(
          text="\u2705 Weekly" if period == "weekly" else "Weekly",
          callback_data="lb:weekly",
      ),
  )
  kb.row(
      types.InlineKeyboardButton(
          text="\u2705 Monthly" if period == "monthly" else "Monthly",
          callback_data="lb:monthly",
      ),
      types.InlineKeyboardButton(
          text="\u2705 All Time" if period == "all" else "All Time",
          callback_data="lb:all",
      ),
  )
  kb.row(
      types.InlineKeyboardButton(
          text="\U0001f504 Refresh", callback_data=f"lb:{period}"
      )
  )
  return kb


def render_leaderboard_text(period="daily"):
  today_str = datetime.now().strftime("%d/%m/%Y")
  label_map = {
      "daily": f"Daily Leaderboard ({today_str})",
      "weekly": "Weekly Leaderboard",
      "monthly": "Monthly Leaderboard",
      "all": "All Time Leaderboard",
  }
  title = label_map.get(period, f"Daily Leaderboard ({today_str})")
  return (
      "\U0001f3c6 <b>USER LEADERBOARD</b>\n"
      "<i>Who received the most OTPs?</i>\n\n"
      f"\U0001f3c5 <b>{title}</b>\n"
      "1 \U0001f947 1 OTPs \u00b7 <b>RAJA VIP</b>\n\n"
      "<b>Total OTPs:</b> <code>1,009</code>\n"
      f"<i>Updated:</i> <code>{now_str()}</code>"
  )


def wallet_center_markup():
  kb = types.InlineKeyboardMarkup(row_width=2)
  kb.row(
      types.InlineKeyboardButton(
          text="\U0001f4b3 Set Wallet", callback_data="wal_set"
      ),
      types.InlineKeyboardButton(
          text="\U0001f4b8 Withdraw", callback_data="wal_wd"
      ),
  )
  kb.row(
      types.InlineKeyboardButton(
          text="\U0001f4e2 Share Bot", url=NUMBER_BOT_URL
      ),
      types.InlineKeyboardButton(
          text="\U0001f517 Copy Referral Link", callback_data="wal_ref"
      ),
  )
  return kb


def render_wallet_center_text(uid):
  bal = get_balance(uid)
  hist = get_user_history(uid, limit=100)
  otp_count = sum(1 for h in hist if h.get("type") == "otp_charge")
  return (
      "\U0001f4b0 <b>Wallet Center</b>\n\n"
      f"\U0001f194 <b>User ID:</b> <code>{uid}</code>\n"
      f"\U0001f4b5 <b>Balance:</b> <code>{bal:.4f} {CURRENCY}</code>\n"
      f"\U0001f4b3 <b>Total Paid:</b> <code>0.0000 {CURRENCY}</code>\n"
      f"\U0001f465 <b>Referrals:</b> <code>0</code>\n"
      f"\U0001f4e9 <b>OTP Received:</b> <code>{otp_count}</code>\n\n"
      f"\u26a0\ufe0f <b>Minimum Withdraw:</b> <code>0.0200 {CURRENCY}</code>\n"
      f"\U0001f310 <b>Network Fee:</b> <code>0%</code>\n\n"
      "\U0001f4b8 <b>Method:</b> <code>Not set</code>\n"
      "\U0001f4cd <b>Address:</b> <code>Not set</code>\n"
      f"\U0001f381 <b>Per Refer:</b> <code>0.0000 {CURRENCY}</code>"
  )


def ws_checker_panel_markup(sel_num=None):
  kb = types.InlineKeyboardMarkup(row_width=2)
  kb.row(
      types.InlineKeyboardButton(
          text="\u2795 Add Account", callback_data="wsc_add"
      ),
      types.InlineKeyboardButton(
          text="\u274c Remove Account", callback_data="wsc_rem"
      ),
  )
  kb.row(
      types.InlineKeyboardButton(
          text="\U0001f4cb Bulk Number Check", callback_data="wsc_bulk"
      ),
      types.InlineKeyboardButton(
          text="\U0001f4ca Checker Stats", callback_data="wsc_stats"
      ),
  )
  kb.row(
      types.InlineKeyboardButton(
          text=f"{ACTIVE_THEME['accent']} WS Checker", url=WS_CHECKER_URL
      )
  )
  return kb


def render_ws_checker_text(sel_num=None):
  target_line = (
      f"\U0001f4f1 <b>Target Number:</b> <code>{esc(sel_num)}</code>\n\n"
      if sel_num
      else ""
  )
  return (
      f"{target_line}"
      "\u2728 <b>Fresh WhatsApp \u2014 Long-Term Use Tips</b>\n"
      "\u2022 Use aged accounts (2\u20133+ days old)\n"
      "\u2022 Add a profile photo (DP)\n"
      "\u2022 Set Status / About\n"
      "\u2022 Follow these tips for longer usage with more safety\n\n"
      "<b>Checker:</b> <code>Not connected</code>"
  )


# ---------------- MAIN BOT HANDLERS ----------------


@bot.message_handler(commands=["start"])
def cmd_start(message):
  uid = message.from_user.id
  if not has_joined_required_group(uid):
    send_force_join_prompt(message.chat.id)
    return
  open_main_menu(message.chat.id, user_id=uid)


@bot.message_handler(commands=["admin"])
def cmd_main_admin(message):
  if message.from_user.id not in ADMIN_IDS:
    return
  set_admin_state(message.from_user.id, None)
  bot.send_message(
      message.chat.id,
      render_admin_panel_text(),
      reply_markup=admin_panel_keyboard(),
  )


@bot.callback_query_handler(func=lambda call: call.data == "check_joined")
def cb_check_joined(call):
  uid = call.from_user.id
  if has_joined_required_group(uid):
    bot.answer_callback_query(
        call.id, text="Verification successful! Menu open ho raha hai."
    )
    try:
      bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
      pass
    open_main_menu(call.message.chat.id, user_id=uid)
  else:
    bot.answer_callback_query(
        call.id,
        text="Aapne abhi group join nahi kiya!",
        show_alert=True,
    )


@bot.callback_query_handler(func=lambda call: call.data == "open_get_number")
def cb_open_get_number(call):
  uid = call.from_user.id
  if not has_joined_required_group(uid):
    bot.answer_callback_query(
        call.id, text="Pehle group join karein!", show_alert=True
    )
    send_force_join_prompt(call.message.chat.id)
    return
  bot.answer_callback_query(call.id)
  with get_user_lock(uid):
    send_service_picker(
        call.message.chat.id, user_id=uid, keep_msg_id=call.message.message_id
    )


@bot.message_handler(commands=["stats"])
def cmd_stats(message):
  if message.from_user.id not in ADMIN_IDS:
    return
  try:
    stats = fetch_api_stats()
    replace_active_panel_message(
        message.chat.id,
        message.from_user.id,
        f"\U0001f4ca <b>TempNum V3 API Stats</b>\n<code>{esc(json.dumps(stats, indent=2))}</code>",
    )
  except Exception as e:
    bot.send_message(message.chat.id, f"Stats fetch error: {esc(e)}")


@bot.message_handler(
    func=lambda m: (m.text or "").strip()
    in [
        "Get Number",
        "\U0001f7e2 Get Number",
        "\U0001f7e1 Get Number",
        "Buy Number",
        "Services",
        "Available Country",
        f"{ACTIVE_THEME['high_stock']} Available Country",
    ]
)
def cmd_get_number(message):
  uid = message.from_user.id
  if not has_joined_required_group(uid):
    send_force_join_prompt(
        message.chat.id,
        f"{ACTIVE_THEME['mid_stock']} <b>Pehle group join karein, uske baad hi menu open hoga.</b>",
    )
    return
  with get_user_lock(uid):
    send_service_picker(message.chat.id, user_id=uid)


@bot.message_handler(
    func=lambda m: (m.text or "").strip()
    in ["Search Prefix", "\U0001f50d Search Prefix"]
)
def cmd_search_prefix_menu(message):
  uid = message.from_user.id
  if not has_joined_required_group(uid):
    send_force_join_prompt(message.chat.id)
    return
  with get_user_lock(uid):
    sess = get_user_session(uid)
    update_user_session(
        uid,
        {
            "service": sess.get("service") or "whatsapp",
            "range_idx": int(sess.get("range_idx") or 0),
            "awaiting_prefix": True,
        },
    )
    kb = types.InlineKeyboardMarkup()
    kb.add(
        types.InlineKeyboardButton(text="\u274c Cancel", callback_data="pfx_cancel")
    )
    replace_active_panel_message(
        message.chat.id,
        uid,
        "\U0001f4e5 <b>Set Prefix</b>\n\n"
        "Send the number prefix you want (digits).\n"
        "Example: <code>382382</code>\n"
        "Send <code>0</code> to clear the prefix.",
        reply_markup=kb,
    )


@bot.message_handler(
    func=lambda m: (m.text or "").strip() in ["Top Prefix", "\U0001f525 Top Prefix"]
)
def cmd_top_prefix(message):
  uid = message.from_user.id
  if not has_joined_required_group(uid):
    send_force_join_prompt(message.chat.id)
    return
  with get_user_lock(uid):
    replace_active_panel_message(
        message.chat.id,
        uid,
        render_top_prefix_text(),
        reply_markup=top_prefix_markup(),
    )


@bot.message_handler(
    func=lambda m: (m.text or "").strip()
    in ["Live Traffic", "\U0001f4c8 Live Traffic"]
)
def cmd_live_traffic(message):
  uid = message.from_user.id
  if not has_joined_required_group(uid):
    send_force_join_prompt(message.chat.id)
    return
  with get_user_lock(uid):
    replace_active_panel_message(
        message.chat.id,
        uid,
        render_live_traffic_text(),
        reply_markup=live_traffic_markup(),
    )


@bot.message_handler(
    func=lambda m: (m.text or "").strip()
    in ["Leaderboard", "\U0001f3c6 Leaderboard"]
)
def cmd_leaderboard(message):
  uid = message.from_user.id
  if not has_joined_required_group(uid):
    send_force_join_prompt(message.chat.id)
    return
  with get_user_lock(uid):
    replace_active_panel_message(
        message.chat.id,
        uid,
        render_leaderboard_text("daily"),
        reply_markup=leaderboard_markup("daily"),
    )


@bot.message_handler(
    func=lambda m: (m.text or "").strip()
    in [
        "Wallet",
        "\U0001f4b0 Wallet",
        "My Balance",
        "\U0001f4b0 My Balance",
    ]
)
def cmd_balance(message):
  uid = message.from_user.id
  if not has_joined_required_group(uid):
    send_force_join_prompt(message.chat.id)
    return
  with get_user_lock(uid):
    replace_active_panel_message(
        message.chat.id,
        uid,
        render_wallet_center_text(uid),
        reply_markup=wallet_center_markup(),
    )


@bot.message_handler(
    func=lambda m: (m.text or "").strip()
    in ["Add Balance", "\U0001f4b3 Add Balance"]
)
def cmd_add_balance_info(message):
  uid = message.from_user.id
  if not has_joined_required_group(uid):
    send_force_join_prompt(message.chat.id)
    return
  with get_user_lock(uid):
    replace_active_panel_message(message.chat.id, uid, payment_details_text())


@bot.message_handler(
    func=lambda m: (m.text or "").strip()
    in ["WS Checker", "\U0001f50d WS Checker"]
)
def cmd_ws_checker_menu(message):
  uid = message.from_user.id
  if not has_joined_required_group(uid):
    send_force_join_prompt(message.chat.id)
    return
  with get_user_lock(uid):
    sess = get_user_session(uid)
    sel_num = sess.get("selected_number")
    replace_active_panel_message(
        message.chat.id,
        uid,
        render_ws_checker_text(sel_num),
        reply_markup=ws_checker_panel_markup(sel_num),
    )


@bot.message_handler(
    func=lambda m: (m.text or "").strip()
    in [
        "Balance History",
        "\U0001f4dc Balance History",
        "History",
        "Transactions",
    ]
)
def cmd_balance_history(message):
  uid = message.from_user.id
  if not has_joined_required_group(uid):
    send_force_join_prompt(message.chat.id)
    return

  with get_user_lock(uid):
    bal = get_balance(uid)
    entries = get_user_history(uid, limit=15)

    if not entries:
      replace_active_panel_message(
          message.chat.id,
          uid,
          f"\U0001f4dc <b>Balance History</b>\n"
          f"\U0001f4b5 <b>Current Balance:</b> <code>{bal:.4f} {CURRENCY}</code>\n\n"
          "Abhi tak koi balance credit ya OTP deduction record nahi hua.",
      )
      return

    lines = [
        "\U0001f4dc <b>Balance History (Last 15)</b>",
        f"\U0001f4b5 <b>Current Balance:</b> <code>{bal:.4f} {CURRENCY}</code>\n",
    ]
    for item in entries:
      etype = item.get("type", "")
      delta = float(item.get("delta", 0.0))
      after = float(item.get("balance_after", bal))
      note = esc(item.get("note", ""))
      t_str = esc(item.get("time", ""))

      if etype == "otp_charge":
        badge = "\U0001f511 OTP Cut"
        sign_str = f"-{abs(delta):.2f} {CURRENCY}"
      elif etype == "credit":
        badge = f"{ACTIVE_THEME['accent']} Admin Add"
        sign_str = f"+{abs(delta):.2f} {CURRENCY}"
      else:
        badge = f"{ACTIVE_THEME['high_stock']} Update"
        sign_str = (
            f"+{delta:.2f} {CURRENCY}"
            if delta >= 0
            else f"-{abs(delta):.2f} {CURRENCY}"
        )

      note_part = f" ({note})" if note else ""
      lines.append(
          f"\u2022 <b>{badge}</b>: <code>{sign_str}</code>{note_part}\n"
          f"   <i>Remaining:</i> <code>{after:.2f} {CURRENCY}</code> | <code>{t_str}</code>"
      )

    replace_active_panel_message(message.chat.id, uid, "\n".join(lines))


@bot.message_handler(content_types=["photo"])
def handle_payment_screenshot(message):
  uid = message.from_user.id
  if not has_joined_required_group(uid):
    send_force_join_prompt(message.chat.id)
    return

  uname = (
      f"@{message.from_user.username}"
      if message.from_user.username
      else message.from_user.first_name or "User"
  )
  req_id = f"DEP{int(time.time())}{random.randint(10, 99)}"

  file_info = bot.get_file(message.photo[-1].file_id)
  photo_bytes = bot.download_file(file_info.file_path)

  load_store()
  store["pending_deposits"][req_id] = {
      "user_id": uid,
      "username": uname,
      "status": "pending",
      "created_at": now_str(),
  }
  save_store()

  replace_active_panel_message(
      message.chat.id,
      uid,
      f"\U0001f4f8 <b>Payment Screenshot Received!</b>\n"
      f"Request ID: <code>{esc(req_id)}</code>\n"
      "Aapka screenshot approval bot ko bhej diya gaya hai. Verify hotay hi balance add kar diya jayega.",
  )

  admin_caption = (
      f"\U0001f514 <b>New Payment Screenshot</b>\n\n"
      f"\u2022 <b>Request ID:</b> <code>{esc(req_id)}</code>\n"
      f"\u2022 <b>User:</b> {esc(uname)} (<code>{uid}</code>)\n"
      f"\u2022 <b>Time:</b> <code>{now_str()}</code>\n\n"
      "Amount select karein ya <b>Custom Amount</b> dabayein:"
  )

  for admin_id in ADMIN_IDS:
    try:
      approval_bot.send_photo(
          admin_id,
          photo_bytes,
          caption=admin_caption,
          reply_markup=build_approval_bot_keyboard(req_id),
      )
    except Exception as e:
      print(f"Approval bot se admin {admin_id} ko screenshot error:", e)


@bot.message_handler(
    func=lambda m: (m.text or "").strip()
    in ["My Numbers", "\U0001f4f1 My Numbers"]
)
def cmd_my_numbers(message):
  uid = message.from_user.id
  if not has_joined_required_group(uid):
    send_force_join_prompt(message.chat.id)
    return
  with get_user_lock(uid):
    load_store()
    now_ts = time.time()
    user_nums = [
        (num, info)
        for num, info in store["active_numbers"].items()
        if info.get("user_id") == uid
    ]
    if not user_nums:
      replace_active_panel_message(
          message.chat.id,
          uid,
          "Aapke paas is waqt koi active allotted number nahi hai.",
          reply_markup=get_number_keyboard(),
      )
      return

    lines = ["\U0001f4f1 <b>Aapke Allotted Numbers:</b>\n"]
    for num, info in user_nums:
      charged = bool(info.get("otp_charged", False))
      bought_ts = float(info.get("bought_ts") or now_ts)
      left_sec = max(0, int(OTP_TIMEOUT_SECONDS - (now_ts - bought_ts)))
      mins, secs = divmod(left_sec, 60)
      srv_b = service_badge(info.get("service", ""))
      c_lbl = format_country_with_flag_and_red(
          info.get("range", ""),
          fallback_flag=info.get("flag", GLOBE_FLAG),
          has_stock=True,
          badge_emoji=ACTIVE_THEME["high_stock"],
      )
      raw_disp = info.get("display_number") or without_cc_number(num)
      flagged_num = format_number_with_flag(
          raw_disp,
          raw_country=info.get("range", ""),
          dial_code=info.get("dial_code", ""),
          full_digits=info.get("full_digits") or num,
          fallback_flag=info.get("flag", ""),
          has_stock=True,
      )
      if charged:
        status_txt = f"{ACTIVE_THEME['accent']} DM OTP Delivered (0.30 Cut)"
      else:
        status_txt = f"\U0001f7e1 Waiting DM OTP ({mins}m {secs}s left)"
      lines.append(
          f"\u2022 <code>{esc(flagged_num)}</code> \u2014 <b>{esc(srv_b)}</b> ({esc(c_lbl)})\n"
          f"   <i>Status:</i> {status_txt}"
      )
    lines.append(
        "\n<i>10 minutes mein DM OTP na aaye to number khud remove ho jayega.</i>"
    )
    replace_active_panel_message(message.chat.id, uid, "\n".join(lines))


@bot.message_handler(
    func=lambda m: (m.text or "").strip() in ["Channel", "\U0001f4e3 Channel"]
)
def cmd_channel(message):
  uid = message.from_user.id
  if not has_joined_required_group(uid):
    send_force_join_prompt(message.chat.id)
    return
  with get_user_lock(uid):
    kb = types.InlineKeyboardMarkup()
    kb.add(
        types.InlineKeyboardButton(
            text=f"{ACTIVE_THEME['high_stock']} Join Group",
            url=REQUIRED_GROUP_URL,
        )
    )
    replace_active_panel_message(
        message.chat.id, uid, "Hamara group join karein:", reply_markup=kb
    )


@bot.message_handler(
    func=lambda m: bool(
        get_user_session(m.from_user.id).get("awaiting_prefix")
    )
    and m.text
    and not m.text.startswith("/")
)
def handle_prefix_input(message):
  uid = message.from_user.id
  sess = get_user_session(uid)
  raw_txt = (message.text or "").strip()
  pfx_digits = only_digits(raw_txt)
  if not pfx_digits:
    kb = types.InlineKeyboardMarkup()
    kb.add(
        types.InlineKeyboardButton(
            text="\u274c Cancel", callback_data="pfx_cancel"
        )
    )
    replace_active_panel_message(
        message.chat.id,
        uid,
        "\U0001f4e5 <b>Set Prefix</b>\n\n"
        "Send valid digits prefix (example: <code>382382</code>) or <code>0</code> to clear:",
        reply_markup=kb,
    )
    return

  clear_pfx = pfx_digits == "0"
  effective_pfx = None if clear_pfx else pfx_digits
  service_slug = sess.get("service") or "whatsapp"
  idx = int(sess.get("range_idx") or 0)
  apply_cc = bool(sess.get("cc_applied", False))
  update_user_session(
      uid, {"awaiting_prefix": False, "prefix_filter": effective_pfx}
  )

  with get_user_lock(uid):
    try:
      card_text, markup_or_err, _, _, _, _ = allot_numbers_batch(
          uid,
          service_slug,
          idx,
          count=3,
          prefix_filter=effective_pfx,
          apply_cc=apply_cc,
      )
      if card_text is None:
        replace_active_panel_message(message.chat.id, uid, markup_or_err)
      else:
        replace_active_panel_message(
            message.chat.id, uid, card_text, reply_markup=markup_or_err
        )
    except Exception as e:
      bot.send_message(
          message.chat.id,
          "Prefix numbers load karte waqt error aaya, dobara try karein.",
      )
      print("handle_prefix_input error:", e)


@bot.callback_query_handler(func=lambda call: call.data == "pfx_cancel")
def cb_pfx_cancel(call):
  uid = call.from_user.id
  with get_user_lock(uid):
    sess = get_user_session(uid)
    update_user_session(uid, {"awaiting_prefix": False})
    service_slug = sess.get("service") or "whatsapp"
    idx = int(sess.get("range_idx") or 0)
    rng = sess.get("range_name") or "Unknown"
    dial_code = sess.get("dial_code") or "+92"
    pfx = sess.get("prefix_filter")
    apply_cc = bool(sess.get("cc_applied", False))
    flag = sess.get("flag") or GLOBE_FLAG

    load_store()
    allotted_disp = []
    for _, info in store.get("active_numbers", {}).items():
      if (
          isinstance(info, dict)
          and info.get("user_id") == uid
          and not info.get("otp_charged", False)
      ):
        d_val = info.get("display_number") or format_number_for_cc_state(
            info.get("full_digits") or "",
            dial_code=dial_code,
            cc_applied=apply_cc,
        )
        if d_val and d_val not in allotted_disp:
          allotted_disp.append(d_val)

    bot.answer_callback_query(call.id, text="Cancelled")
    if allotted_disp:
      card_text = format_allocated_card_text(
          service_slug,
          rng,
          flag,
          dial_code,
          prefix_filter=pfx,
          cc_applied=apply_cc,
          has_stock=True,
      )
      kb_out = build_allocated_card_keyboard(
          allotted_disp,
          service_slug,
          idx,
          dial_code=dial_code,
          cc_applied=apply_cc,
          flag=flag,
          raw_country=rng,
          has_stock=True,
      )
      replace_active_panel_message(
          call.message.chat.id,
          uid,
          card_text,
          reply_markup=kb_out,
          keep_msg_id=call.message.message_id,
      )
    else:
      send_service_picker(
          call.message.chat.id, user_id=uid, keep_msg_id=call.message.message_id
      )


@bot.callback_query_handler(
    func=lambda call: call.data in ["refresh_top_pfx", "refresh_traffic"]
)
def cb_refresh_stats_views(call):
  uid = call.from_user.id
  with get_user_lock(uid):
    bot.answer_callback_query(call.id, text="Refreshed")
    if call.data == "refresh_top_pfx":
      replace_active_panel_message(
          call.message.chat.id,
          uid,
          render_top_prefix_text(),
          reply_markup=top_prefix_markup(),
          keep_msg_id=call.message.message_id,
      )
    else:
      replace_active_panel_message(
          call.message.chat.id,
          uid,
          render_live_traffic_text(),
          reply_markup=live_traffic_markup(),
          keep_msg_id=call.message.message_id,
      )


@bot.callback_query_handler(func=lambda call: call.data.startswith("lb:"))
def cb_leaderboard_tab(call):
  uid = call.from_user.id
  period = call.data.split(":", 1)[1]
  with get_user_lock(uid):
    bot.answer_callback_query(call.id)
    replace_active_panel_message(
        call.message.chat.id,
        uid,
        render_leaderboard_text(period),
        reply_markup=leaderboard_markup(period),
        keep_msg_id=call.message.message_id,
    )


@bot.callback_query_handler(
    func=lambda call: call.data
    in [
        "wal_set",
        "wal_wd",
        "wal_ref",
        "wsc_add",
        "wsc_rem",
        "wsc_bulk",
        "wsc_stats",
    ]
)
def cb_wallet_and_wsc_actions(call):
  uid = call.from_user.id
  act = call.data
  if act == "wal_ref":
    bot.answer_callback_query(
        call.id, text=f"Ref Link: {NUMBER_BOT_URL}?start={uid}", show_alert=True
    )
    return
  if act in ("wal_set", "wal_wd"):
    bot.answer_callback_query(call.id)
    with get_user_lock(uid):
      replace_active_panel_message(
          call.message.chat.id,
          uid,
          payment_details_text(),
          keep_msg_id=call.message.message_id,
      )
    return
  bot.answer_callback_query(call.id, text="WS Checker option updated")


@bot.callback_query_handler(func=lambda call: call.data == "back_srv")
def cb_back_srv(call):
  uid = call.from_user.id
  if not has_joined_required_group(uid):
    bot.answer_callback_query(
        call.id, text="Pehle group join karein!", show_alert=True
    )
    send_force_join_prompt(call.message.chat.id)
    return
  if should_skip_duplicate_action(uid, "back_srv"):
    bot.answer_callback_query(call.id)
    return
  bot.answer_callback_query(call.id)
  with get_user_lock(uid):
    send_service_picker(
        call.message.chat.id, user_id=uid, keep_msg_id=call.message.message_id
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("srv:"))
def cb_service(call):
  uid = call.from_user.id
  if not has_joined_required_group(uid):
    bot.answer_callback_query(
        call.id, text="Pehle group join karein!", show_alert=True
    )
    send_force_join_prompt(call.message.chat.id)
    return
  service_slug = call.data.split(":", 1)[1]
  if should_skip_duplicate_action(uid, f"srv:{service_slug}"):
    bot.answer_callback_query(call.id)
    return
  bot.answer_callback_query(call.id, text="Stock load ho raha hai...")

  with get_user_lock(uid):
    try:
      send_service_ranges_view(
          call.message.chat.id,
          uid,
          service_slug,
          message_id=call.message.message_id,
      )
    except Exception as e:
      bot.send_message(
          call.message.chat.id,
          "Internet ya API se data laane mein masla aaya, thori der baad try karein.",
      )
      print("cb_service error:", e)


@bot.callback_query_handler(func=lambda call: call.data.startswith("buy:"))
def cb_buy_number(call):
  uid = call.from_user.id
  if not has_joined_required_group(uid):
    bot.answer_callback_query(
        call.id, text="Pehle group join karein!", show_alert=True
    )
    send_force_join_prompt(call.message.chat.id)
    return
  try:
    _, service_slug, idx_str = call.data.split(":", 2)
    idx = int(idx_str)
  except ValueError:
    bot.answer_callback_query(call.id, text="Invalid range data.")
    return

  if should_skip_duplicate_action(uid, f"buy:{service_slug}:{idx}"):
    bot.answer_callback_query(call.id)
    return

  bot.answer_callback_query(call.id, text="Numbers allocate ho rahe hain...")

  with get_user_lock(uid):
    try:
      card_text, markup_or_err, _, _, _, _ = allot_numbers_batch(
          uid, service_slug, idx, count=3, apply_cc=False
      )
      if card_text is None:
        replace_active_panel_message(
            call.message.chat.id,
            uid,
            markup_or_err,
            keep_msg_id=call.message.message_id,
        )
      else:
        replace_active_panel_message(
            call.message.chat.id,
            uid,
            card_text,
            reply_markup=markup_or_err,
            keep_msg_id=call.message.message_id,
        )
    except Exception as e:
      bot.send_message(
          call.message.chat.id,
          "Number allocate karte waqt network error aaya, dobara try karein.",
      )
      print("cb_buy_number error:", e)


@bot.callback_query_handler(func=lambda call: call.data.startswith("copy_only:"))
def cb_copy_only_number(call):
  full_d = only_digits(call.data.split(":", 1)[1])
  uid = call.from_user.id
  sess = get_user_session(uid)
  cc_applied = bool(sess.get("cc_applied", False))
  dial_code = sess.get("dial_code") or "+92"
  shown = format_number_for_cc_state(
      full_d, dial_code=dial_code, cc_applied=cc_applied
  )
  bot.answer_callback_query(call.id, text=f"Copied: {shown}", show_alert=False)


@bot.callback_query_handler(func=lambda call: call.data.startswith("pick_num:"))
def cb_pick_number(call):
  full_d = only_digits(call.data.split(":", 1)[1])
  uid = call.from_user.id

  with get_user_lock(uid):
    sess = get_user_session(uid)
    cc_applied = bool(sess.get("cc_applied", False))
    dial_code = sess.get("dial_code") or "+92"
    rng = sess.get("range_name") or "Unknown"
    srv_slug = sess.get("service") or "whatsapp"
    idx = int(sess.get("range_idx") or 0)
    pfx = sess.get("prefix_filter")
    flg = sess.get("flag") or resolve_flag(
        raw_country=rng, dial_code=dial_code, full_digits=full_d, has_stock=True
    )
    raw_shown = format_number_for_cc_state(
        full_d, dial_code=dial_code, cc_applied=cc_applied
    )
    flagged_shown = format_number_with_flag(
        raw_shown,
        raw_country=rng,
        dial_code=dial_code,
        full_digits=full_d,
        fallback_flag=flg,
        has_stock=True,
    )
    update_user_session(uid, {"selected_number": flagged_shown})
    bot.answer_callback_query(call.id, text="Copied", show_alert=False)

    load_store()
    allotted_disp = []
    for _, info in store.get("active_numbers", {}).items():
      if (
          isinstance(info, dict)
          and info.get("user_id") == uid
          and not info.get("otp_charged", False)
      ):
        d_val = info.get("display_number") or format_number_for_cc_state(
            info.get("full_digits") or "",
            dial_code=dial_code,
            cc_applied=cc_applied,
        )
        if d_val and d_val not in allotted_disp:
          allotted_disp.append(d_val)
    if not allotted_disp:
      allotted_disp = [raw_shown]

    card_text = format_allocated_card_text(
        srv_slug,
        rng,
        flg,
        dial_code,
        prefix_filter=pfx,
        cc_applied=cc_applied,
        has_stock=True,
        selected_info={"flagged": flagged_shown, "full_d": full_d},
    )
    kb_out = build_allocated_card_keyboard(
        allotted_disp,
        srv_slug,
        idx,
        dial_code=dial_code,
        cc_applied=cc_applied,
        flag=flg,
        raw_country=rng,
        has_stock=True,
    )
    replace_active_panel_message(
        call.message.chat.id,
        uid,
        card_text,
        reply_markup=kb_out,
        keep_msg_id=call.message.message_id,
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("add_cc:"))
def cb_add_cc(call):
  uid = call.from_user.id
  if not has_joined_required_group(uid):
    bot.answer_callback_query(
        call.id, text="Pehle group join karein!", show_alert=True
    )
    return
  try:
    _, service_slug, idx_str = call.data.split(":", 2)
    idx = int(idx_str)
  except ValueError:
    return

  if should_skip_duplicate_action(uid, f"add_cc:{service_slug}:{idx}"):
    bot.answer_callback_query(call.id)
    return

  with get_user_lock(uid):
    sess = get_user_session(uid)
    dial_code = sess.get("dial_code") or "+92"
    rng = sess.get("range_name") or "Unknown"
    pfx = sess.get("prefix_filter")
    flag, _ = detect_flag_and_country(
        {"country": rng, "range": rng, "numberstock": 1}
    )

    bot.answer_callback_query(call.id, text="Country code added")
    updated_list = _sync_active_numbers_cc_state(
        uid, service_slug, rng, dial_code, cc_applied=True, flag=flag
    )

    if not updated_list:
      try:
        card_text, markup_or_err, _, _, _, _ = allot_numbers_batch(
            uid, service_slug, idx, count=3, prefix_filter=pfx, apply_cc=True
        )
        if card_text is None:
          replace_active_panel_message(
              call.message.chat.id,
              uid,
              markup_or_err,
              keep_msg_id=call.message.message_id,
          )
          return
        card_out, kb_out = card_text, markup_or_err
      except Exception as e:
        print("cb_add_cc error:", e)
        return
    else:
      card_out = format_allocated_card_text(
          service_slug,
          rng,
          flag,
          dial_code,
          prefix_filter=pfx,
          cc_applied=True,
          has_stock=True,
      )
      kb_out = build_allocated_card_keyboard(
          updated_list,
          service_slug,
          idx,
          dial_code=dial_code,
          cc_applied=True,
          flag=flag,
          raw_country=rng,
          has_stock=True,
      )

    replace_active_panel_message(
        call.message.chat.id,
        uid,
        card_out,
        reply_markup=kb_out,
        keep_msg_id=call.message.message_id,
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("rem_cc:"))
def cb_remove_cc(call):
  uid = call.from_user.id
  if not has_joined_required_group(uid):
    bot.answer_callback_query(
        call.id, text="Pehle group join karein!", show_alert=True
    )
    return
  try:
    _, service_slug, idx_str = call.data.split(":", 2)
    idx = int(idx_str)
  except ValueError:
    return

  if should_skip_duplicate_action(uid, f"rem_cc:{service_slug}:{idx}"):
    bot.answer_callback_query(call.id)
    return

  with get_user_lock(uid):
    sess = get_user_session(uid)
    dial_code = sess.get("dial_code") or "+92"
    rng = sess.get("range_name") or "Unknown"
    pfx = sess.get("prefix_filter")
    flag, _ = detect_flag_and_country(
        {"country": rng, "range": rng, "numberstock": 1}
    )

    bot.answer_callback_query(call.id, text="Country code removed")
    updated_list = _sync_active_numbers_cc_state(
        uid, service_slug, rng, dial_code, cc_applied=False, flag=flag
    )

    if not updated_list:
      try:
        card_text, markup_or_err, _, _, _, _ = allot_numbers_batch(
            uid, service_slug, idx, count=3, prefix_filter=pfx, apply_cc=False
        )
        if card_text is None:
          replace_active_panel_message(
              call.message.chat.id,
              uid,
              markup_or_err,
              keep_msg_id=call.message.message_id,
          )
          return
        card_out, kb_out = card_text, markup_or_err
      except Exception as e:
        print("cb_remove_cc error:", e)
        return
    else:
      card_out = format_allocated_card_text(
          service_slug,
          rng,
          flag,
          dial_code,
          prefix_filter=pfx,
          cc_applied=False,
          has_stock=True,
      )
      kb_out = build_allocated_card_keyboard(
          updated_list,
          service_slug,
          idx,
          dial_code=dial_code,
          cc_applied=False,
          flag=flag,
          raw_country=rng,
          has_stock=True,
      )

    replace_active_panel_message(
        call.message.chat.id,
        uid,
        card_out,
        reply_markup=kb_out,
        keep_msg_id=call.message.message_id,
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("chg_cntry:"))
def cb_change_country(call):
  uid = call.from_user.id
  if not has_joined_required_group(uid):
    bot.answer_callback_query(
        call.id, text="Pehle group join karein!", show_alert=True
    )
    return
  service_slug = call.data.split(":", 2)[1]
  if should_skip_duplicate_action(uid, f"chg_cntry:{service_slug}"):
    bot.answer_callback_query(call.id)
    return
  bot.answer_callback_query(call.id, text="Countries load ho rahi hain...")
  with get_user_lock(uid):
    try:
      send_service_ranges_view(
          call.message.chat.id,
          uid,
          service_slug,
          message_id=call.message.message_id,
      )
    except Exception as e:
      print("cb_change_country error:", e)


@bot.callback_query_handler(func=lambda call: call.data.startswith("set_pfx:"))
def cb_set_prefix(call):
  uid = call.from_user.id
  if not has_joined_required_group(uid):
    bot.answer_callback_query(
        call.id, text="Pehle group join karein!", show_alert=True
    )
    return
  try:
    _, service_slug, idx_str = call.data.split(":", 2)
    idx = int(idx_str)
  except ValueError:
    return

  with get_user_lock(uid):
    sess = get_user_session(uid)
    rng_label = sess.get("range_name") or "Selected Range"
    update_user_session(
        uid,
        {
            "service": service_slug,
            "range_idx": idx,
            "awaiting_prefix": True,
        },
    )
    bot.answer_callback_query(call.id)
    kb = types.InlineKeyboardMarkup()
    kb.add(
        types.InlineKeyboardButton(text="\u274c Cancel", callback_data="pfx_cancel")
    )
    replace_active_panel_message(
        call.message.chat.id,
        uid,
        f"\U0001f4e5 <b>Set Prefix \u2014 {esc(rng_label)}</b>\n\n"
        "Send the number prefix you want (digits).\n"
        "Example: <code>382382</code>\n"
        "Send <code>0</code> to clear the prefix.",
        reply_markup=kb,
        keep_msg_id=call.message.message_id,
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("chg_num:"))
def cb_change_number(call):
  uid = call.from_user.id
  if not has_joined_required_group(uid):
    bot.answer_callback_query(
        call.id, text="Pehle group join karein!", show_alert=True
    )
    return
  try:
    _, service_slug, idx_str = call.data.split(":", 2)
    idx = int(idx_str)
  except ValueError:
    return

  if should_skip_duplicate_action(uid, f"chg_num:{service_slug}:{idx}"):
    bot.answer_callback_query(call.id)
    return

  sess = get_user_session(uid)
  pfx = sess.get("prefix_filter")
  apply_cc = bool(sess.get("cc_applied", False))
  bot.answer_callback_query(call.id, text="Naye numbers allot ho rahe hain...")

  with get_user_lock(uid):
    try:
      card_text, markup_or_err, _, _, _, _ = allot_numbers_batch(
          uid, service_slug, idx, count=3, prefix_filter=pfx, apply_cc=apply_cc
      )
      if card_text is None:
        replace_active_panel_message(
            call.message.chat.id,
            uid,
            markup_or_err,
            keep_msg_id=call.message.message_id,
        )
      else:
        replace_active_panel_message(
            call.message.chat.id,
            uid,
            card_text,
            reply_markup=markup_or_err,
            keep_msg_id=call.message.message_id,
        )
    except Exception as e:
      print("cb_change_number error:", e)


# ---------------- APPROVAL & ADMIN BOT HANDLERS ----------------


@approval_bot.message_handler(commands=["start", "admin"])
def adm_cmd_start(message):
  if message.from_user.id not in ADMIN_IDS:
    return
  set_admin_state(message.from_user.id, None)
  approval_bot.send_message(
      message.chat.id,
      render_admin_panel_text(),
      reply_markup=admin_panel_keyboard(),
  )


@approval_bot.message_handler(commands=["addbal", "subbal", "user"])
def adm_quick_commands(message):
  if message.from_user.id not in ADMIN_IDS:
    return
  parts = (message.text or "").strip().split()
  cmd_name = parts[0].lstrip("/").split("@")[0].lower()

  if cmd_name == "user":
    if len(parts) < 2:
      approval_bot.send_message(
          message.chat.id, "Usage: <code>/user USER_ID</code>"
      )
      return
    try:
      target_uid = int(parts[1])
    except ValueError:
      approval_bot.send_message(message.chat.id, "Invalid User ID.")
      return
    bal = get_balance(target_uid)
    hold = get_reserved_total_for_user(target_uid)
    hist = get_user_history(target_uid, limit=5)
    hist_txt = (
        "\n".join(
            f"\u2022 <code>{float(h.get('delta', 0.0)):+.2f}</code> ({esc(h.get('type', ''))}) @ <code>{esc(h.get('time', ''))}</code>"
            for h in hist
        )
        or "No recent transactions."
    )
    approval_bot.send_message(
        message.chat.id,
        f"\U0001f464 <b>User Report</b>\n"
        f"\u2022 <b>User ID:</b> <code>{target_uid}</code>\n"
        f"\u2022 <b>Balance:</b> <code>{bal:.2f} {CURRENCY}</code>\n"
        f"\u2022 <b>Active Hold:</b> <code>{hold:.2f} {CURRENCY}</code>\n\n"
        f"<b>Last 5 Txns:</b>\n{hist_txt}",
    )
    return

  if len(parts) < 3:
    approval_bot.send_message(
        message.chat.id,
        f"Usage: <code>/{cmd_name} USER_ID AMOUNT</code>",
    )
    return
  try:
    target_uid = int(parts[1])
    amt = round(float(parts[2]), 2)
  except ValueError:
    approval_bot.send_message(message.chat.id, "Invalid User ID ya Amount.")
    return
  if amt <= 0:
    approval_bot.send_message(message.chat.id, "Amount 0 se zyada hona chahiye.")
    return

  delta = amt if cmd_name == "addbal" else -amt
  new_bal = apply_balance_change(
      target_uid,
      delta,
      entry_type="credit" if delta > 0 else "adjustment",
      note=f"Admin /{cmd_name}",
      record_history=True,
  )
  if new_bal is None:
    approval_bot.send_message(
        message.chat.id, "Insufficient user balance for deduction."
    )
    return

  try:
    sign_txt = f"+{amt:.2f}" if delta > 0 else f"-{amt:.2f}"
    bot.send_message(
        target_uid,
        f"\U0001f4b0 <b>Balance Update</b>\n"
        f"Change: <code>{sign_txt} {CURRENCY}</code>\n"
        f"Current Balance: <code>{new_bal:.2f} {CURRENCY}</code>",
    )
  except Exception:
    pass

  approval_bot.send_message(
      message.chat.id,
      f"\u2705 Updated User <code>{target_uid}</code> \u2192 <code>{new_bal:.2f} {CURRENCY}</code>",
  )


@approval_bot.callback_query_handler(func=lambda call: True)
def adm_callback_router(call):
  admin_id = call.from_user.id
  if admin_id not in ADMIN_IDS:
    approval_bot.answer_callback_query(
        call.id, text="Admin access required.", show_alert=True
    )
    return

  data = call.data or ""

  if data == "adm_home":
    set_admin_state(admin_id, None)
    approval_bot.answer_callback_query(call.id, text="Refreshed")
    try:
      approval_bot.edit_message_text(
          chat_id=call.message.chat.id,
          message_id=call.message.message_id,
          text=render_admin_panel_text(),
          reply_markup=admin_panel_keyboard(),
      )
    except Exception:
      approval_bot.send_message(
          call.message.chat.id,
          render_admin_panel_text(),
          reply_markup=admin_panel_keyboard(),
      )
    return

  if data == "adm_add_bal":
    set_admin_state(admin_id, {"step": "add_bal"})
    approval_bot.answer_callback_query(call.id)
    approval_bot.send_message(
        call.message.chat.id,
        "\u2795 <b>Add Balance</b>\nBhejein: <code>USER_ID AMOUNT</code>\nExample: <code>123456789 5.00</code>",
    )
    return

  if data == "adm_sub_bal":
    set_admin_state(admin_id, {"step": "sub_bal"})
    approval_bot.answer_callback_query(call.id)
    approval_bot.send_message(
        call.message.chat.id,
        "\u2796 <b>Deduct Balance</b>\nBhejein: <code>USER_ID AMOUNT</code>\nExample: <code>123456789 1.50</code>",
    )
    return

  if data == "adm_check_user":
    set_admin_state(admin_id, {"step": "check_user"})
    approval_bot.answer_callback_query(call.id)
    approval_bot.send_message(
        call.message.chat.id,
        "\U0001f464 <b>Check User</b>\nBhejein: <code>USER_ID</code>",
    )
    return

  if data == "adm_pending":
    load_store()
    approval_bot.answer_callback_query(call.id)
    pending = [
        (rid, info)
        for rid, info in (store.get("pending_deposits") or {}).items()
        if isinstance(info, dict) and info.get("status") == "pending"
    ]
    if not pending:
      approval_bot.send_message(
          call.message.chat.id, "Koi pending deposit request nahi hai."
      )
      return
    lines = ["\U0001f4f8 <b>Pending Deposits:</b>\n"]
    for rid, info in pending[-10:]:
      lines.append(
          f"\u2022 <code>{esc(rid)}</code> | User: <code>{info.get('user_id')}</code> ({esc(info.get('username', ''))}) @ <code>{esc(info.get('created_at', ''))}</code>"
      )
    approval_bot.send_message(call.message.chat.id, "\n".join(lines))
    return

  if data == "adm_stats":
    approval_bot.answer_callback_query(call.id)
    try:
      api_st = fetch_api_stats()
      approval_bot.send_message(
          call.message.chat.id,
          f"\U0001f4ca <b>API Stats</b>\n<code>{esc(json.dumps(api_st, indent=2))}</code>",
      )
    except Exception as e:
      approval_bot.send_message(call.message.chat.id, f"Stats error: {esc(e)}")
    return

  if data.startswith("dep_amt:"):
    _, req_id, amt_str = data.split(":", 2)
    ok, msg_out = finalize_deposit_credit(
        admin_id, req_id, float(amt_str), approval_bot
    )
    approval_bot.answer_callback_query(
        call.id, text="Approved!" if ok else "Error", show_alert=not ok
    )
    try:
      approval_bot.edit_message_caption(
          chat_id=call.message.chat.id,
          message_id=call.message.message_id,
          caption=f"{call.message.caption or ''}\n\n{msg_out}",
      )
    except Exception:
      approval_bot.send_message(call.message.chat.id, msg_out)
    return

  if data.startswith("dep_custom:"):
    req_id = data.split(":", 1)[1]
    set_admin_state(admin_id, {"step": "custom_dep", "req_id": req_id})
    approval_bot.answer_callback_query(call.id)
    approval_bot.send_message(
        call.message.chat.id,
        f"\u270f\ufe0f <b>Custom Deposit Amount</b> for <code>{esc(req_id)}</code>\nAmount bhejein (example: <code>2.50</code>):",
    )
    return

  if data.startswith("dep_no:"):
    req_id = data.split(":", 1)[1]
    ok, msg_out = finalize_deposit_reject(admin_id, req_id)
    approval_bot.answer_callback_query(
        call.id, text="Rejected" if ok else "Error", show_alert=not ok
    )
    try:
      approval_bot.edit_message_caption(
          chat_id=call.message.chat.id,
          message_id=call.message.message_id,
          caption=f"{call.message.caption or ''}\n\n{msg_out}",
      )
    except Exception:
      approval_bot.send_message(call.message.chat.id, msg_out)


@approval_bot.message_handler(
    func=lambda m: m.from_user.id in ADMIN_IDS
    and bool(get_admin_state(m.from_user.id).get("step"))
    and m.text
    and not m.text.startswith("/")
)
def adm_handle_state_input(message):
  admin_id = message.from_user.id
  st = get_admin_state(admin_id)
  step = st.get("step")
  txt = (message.text or "").strip()
  set_admin_state(admin_id, None)

  if step == "custom_dep":
    req_id = st.get("req_id", "")
    try:
      amt = round(float(txt), 2)
    except ValueError:
      approval_bot.send_message(message.chat.id, "Invalid amount.")
      return
    ok, msg_out = finalize_deposit_credit(admin_id, req_id, amt, approval_bot)
    approval_bot.send_message(message.chat.id, msg_out)
    return

  if step == "check_user":
    try:
      target_uid = int(txt)
    except ValueError:
      approval_bot.send_message(message.chat.id, "Invalid User ID.")
      return
    bal = get_balance(target_uid)
    hold = get_reserved_total_for_user(target_uid)
    approval_bot.send_message(
        message.chat.id,
        f"\U0001f464 <b>User {target_uid}</b>\n"
        f"Balance: <code>{bal:.2f} {CURRENCY}</code>\n"
        f"Pending Hold: <code>{hold:.2f} {CURRENCY}</code>",
        reply_markup=admin_panel_keyboard(),
    )
    return

  if step in ("add_bal", "sub_bal"):
    parts = txt.split()
    if len(parts) < 2:
      approval_bot.send_message(
          message.chat.id, "Format: <code>USER_ID AMOUNT</code>"
      )
      return
    try:
      target_uid = int(parts[0])
      amt = round(float(parts[1]), 2)
    except ValueError:
      approval_bot.send_message(message.chat.id, "Invalid User ID ya Amount.")
      return
    if amt <= 0:
      approval_bot.send_message(message.chat.id, "Amount 0 se zyada hona chahiye.")
      return

    delta = amt if step == "add_bal" else -amt
    new_bal = apply_balance_change(
        target_uid,
        delta,
        entry_type="credit" if delta > 0 else "adjustment",
        note=f"Admin panel {step}",
        record_history=True,
    )
    if new_bal is None:
      approval_bot.send_message(message.chat.id, "Balance insufficient.")
      return

    try:
      sign_txt = f"+{amt:.2f}" if delta > 0 else f"-{amt:.2f}"
      bot.send_message(
          target_uid,
          f"\U0001f4b0 <b>Balance Update</b>\n"
          f"Change: <code>{sign_txt} {CURRENCY}</code>\n"
          f"Current Balance: <code>{new_bal:.2f} {CURRENCY}</code>",
      )
    except Exception:
      pass

    approval_bot.send_message(
        message.chat.id,
        f"\u2705 Updated User <code>{target_uid}</code> \u2192 <code>{new_bal:.2f} {CURRENCY}</code>",
        reply_markup=admin_panel_keyboard(),
    )


# ---------------- BACKGROUND WORKERS ----------------


def cleanup_expired_numbers():
  now_ts = time.time()
  expired_items = []

  with data_lock:
    if os.path.exists(DATA_FILE):
      try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
          loaded = json.load(f)
          if isinstance(loaded, dict):
            store["balances"] = loaded.get("balances") or {}
            store["active_numbers"] = loaded.get("active_numbers") or {}
            store["pending_deposits"] = loaded.get("pending_deposits") or {}
            store["stock_snapshot"] = loaded.get("stock_snapshot") or {}
            store["balance_history"] = loaded.get("balance_history") or {}
            store["user_sessions"] = loaded.get("user_sessions") or {}
            store["admin_states"] = loaded.get("admin_states") or {}
            store["last_sms_id"] = loaded.get("last_sms_id")
      except Exception as e:
        print("Cleanup store load error:", e)

    active = store.get("active_numbers") or {}
    to_remove = []
    for d_num, info in active.items():
      if not isinstance(info, dict):
        continue
      if info.get("otp_charged", False):
        continue
      bought_ts = info.get("bought_ts")
      if bought_ts is None and info.get("bought_at"):
        try:
          bought_ts = datetime.strptime(
              str(info["bought_at"]), "%Y-%m-%d %H:%M:%S"
          ).timestamp()
        except Exception:
          bought_ts = now_ts
      if (
          bought_ts is not None
          and (now_ts - float(bought_ts)) >= OTP_TIMEOUT_SECONDS
      ):
        to_remove.append((d_num, dict(info)))

    if to_remove:
      for d_num, info in to_remove:
        del store["active_numbers"][d_num]
        expired_items.append((d_num, info))
      try:
        parent_dir = os.path.dirname(DATA_FILE)
        if parent_dir:
          os.makedirs(parent_dir, exist_ok=True)
        with open(DATA_FILE, "w", encoding="utf-8") as f:
          json.dump(store, f, indent=2)
      except Exception as e:
        print("Cleanup store save error:", e)

  for d_num, info in expired_items:
    uid = info.get("user_id")
    if uid:
      srv_txt = esc(service_badge(info.get("service") or ""))
      c_lbl = esc(
          format_country_with_flag_and_red(
              info.get("range") or "",
              fallback_flag=info.get("flag", GLOBE_FLAG),
              has_stock=True,
              badge_emoji=ACTIVE_THEME["high_stock"],
          )
      )
      raw_disp = info.get("display_number") or without_cc_number(d_num)
      disp_num = esc(
          format_number_with_flag(
              raw_disp,
              raw_country=info.get("range", ""),
              dial_code=info.get("dial_code", ""),
              full_digits=info.get("full_digits") or d_num,
              fallback_flag=info.get("flag", ""),
              has_stock=True,
          )
      )
      try:
        bot.send_message(
            int(uid),
            f"\u23f0 <b>10 Minutes Complete \u2014 No DM OTP</b>\n\n"
            f"Number <code>{disp_num}</code> (<b>{srv_txt}</b> \u00b7 <b>{c_lbl}</b>) par 10 minutes mein OTP nahi aaya, "
            f"isliye number automatically remove kar diya gaya hai (<b>0.00 {esc(CURRENCY)}</b> cut).\n\n"
            "Naya number lene ke liye neeche <b>Get Number</b> dabayein:",
            reply_markup=get_number_keyboard(),
        )
      except Exception as e:
        print(f"Expire DM notify error ({uid}, +{d_num}):", e)


def expired_number_poller():
  while True:
    try:
      cleanup_expired_numbers()
    except Exception as e:
      print("Expired number poller error:", e)
    time.sleep(15)


def format_new_stock_alert(
    service_slug, rng_name, flag, country_name, stock, price
):
  in_stock = int(stock or 0) > 0
  srv_b = service_badge(service_slug)
  c_lbl = format_country_with_flag_and_red(
      country_name,
      fallback_flag=flag,
      has_stock=in_stock,
      badge_emoji=stock_color_badge(stock),
  )
  return (
      "\U0001f195 <b>NEW NUMBER STOCK ADDED!</b>\n\n"
      f"\U0001f4e6 <b>Stock Name / Range:</b> <code>{esc(rng_name)}</code>\n"
      f"<b>Country:</b> <b>{esc(c_lbl)}</b>\n"
      f"\U0001f4f1 <b>Service:</b> <b>{esc(srv_b)}</b>\n"
      f"\U0001f522 <b>Available Stock:</b> <code>{int(stock):,}</code>\n"
      f"\U0001f4b0 <b>Price:</b> <b>{price:.2f} {CURRENCY}</b>\n"
      f"\u23f0 <b>Time:</b> <code>{now_str()}</code>\n\n"
      "<i>Bot open kar ke abhi number buy karein!</i>"
  )


def broadcast_stock_message(service_slug, text):
  markup = build_new_stock_keyboard(service_slug)
  if SMS_GROUP_ID:
    try:
      bot.send_message(SMS_GROUP_ID, text, reply_markup=markup)
    except Exception as e:
      print("Group stock alert error:", e)
  for admin_id in ADMIN_IDS:
    try:
      bot.send_message(admin_id, text, reply_markup=markup)
    except Exception:
      pass


def stock_poller():
  global stock_initialized
  load_store()
  snapshot = dict(store.get("stock_snapshot") or {})
  if snapshot:
    stock_initialized = True

  while True:
    try:
      changed = False
      for _, service_slug in SERVICES_ORDER:
        res = fetch_ranges(
            service_slug,
            page=1,
            limit=50,
            include_numbers=False,
        )
        items = res.get("data") or []
        price = SERVICE_PRICES.get(service_slug, OTP_PRICE)

        for row in items:
          rng_name = str(
              row.get("range") or row.get("country") or "Unknown"
          ).strip()
          stock_val = int(row.get("numberstock") or 0)
          key = f"{service_slug}:{rng_name}"
          prev_stock = int(snapshot.get(key, 0))

          if stock_initialized and stock_val > 0 and stock_val > prev_stock:
            flag, country_name = detect_flag_and_country(row)
            alert_text = format_new_stock_alert(
                service_slug, rng_name, flag, country_name, stock_val, price
            )
            broadcast_stock_message(service_slug, alert_text)

          if snapshot.get(key) != stock_val:
            snapshot[key] = stock_val
            changed = True

        time.sleep(1)

      if not stock_initialized:
        stock_initialized = True
        changed = True

      if changed:
        load_store()
        store["stock_snapshot"] = snapshot
        save_store()

    except Exception as e:
      print("Stock poller error:", e)

    time.sleep(10)


def build_otp_card_markup(otp_code):
  code_str = str(otp_code or "OTP").strip()
  safe_cb = f"otp:{code_str}"[:60]

  kb = types.InlineKeyboardMarkup(row_width=2)
  otp_btn = types.InlineKeyboardButton(
      text=f"\U0001f511 {code_str}",
      callback_data=safe_cb,
  )
  proxy_btn = types.InlineKeyboardButton(text="\U0001f6e1 Proxy", url=PROXY_URL)
  channel_btn = types.InlineKeyboardButton(
      text=f"{ACTIVE_THEME['high_stock']} Channel", url=CHANNEL_URL
  )
  number_btn = types.InlineKeyboardButton(
      text=f"{ACTIVE_THEME['accent']} Number", url=NUMBER_BOT_URL
  )
  kb.row(otp_btn, proxy_btn)
  kb.row(channel_btn, number_btn)
  return kb


def format_otp_message(
    item, charged_amt=None, remaining_bal=None, include_billing=True
):
  raw_country = str(item.get("country") or "").strip()
  c_lbl = format_country_with_flag_and_red(
      raw_country,
      has_stock=True,
      badge_emoji=ACTIVE_THEME["high_stock"],
  )

  raw_srv = str(
      item.get("service") or item.get("service_code") or ""
  ).strip()
  srv_b = service_badge(raw_srv or "whatsapp")
  srv_label = SERVICE_NAMES.get(
      raw_srv.lower(), raw_srv.capitalize() if raw_srv else "WhatsApp"
  )

  sms_time = str(
      item.get("time")
      or item.get("created_at")
      or item.get("date")
      or now_str()
  ).strip()

  full_num_plain = format_full_number(item.get("number"))
  flagged_num = format_number_with_flag(
      full_num_plain,
      raw_country=raw_country,
      full_digits=full_num_plain,
      has_stock=True,
  )
  otp = extract_otp_code(item)

  raw_msg = str(
      item.get("message") or item.get("sms") or item.get("text") or ""
  ).strip()
  if not raw_msg:
    raw_msg = (
        f"Your {srv_label} code {otp}\n"
        "Dont share this code with others\n"
        "Thanks For Using This Bot! \U0001f6e1\ufe0f"
    )

  billing_block = ""
  if (
      include_billing
      and charged_amt is not None
      and remaining_bal is not None
  ):
    billing_block = (
        f"\n\U0001f4b8 <b>OTP Cut:</b> <code>-{charged_amt:.2f} {CURRENCY}</code>\n"
        f"\U0001f4b3 <b>Remaining Balance:</b> <code>{remaining_bal:.2f} {CURRENCY}</code>\n"
    )

  return (
      f"\U0001f514<b>RAJA PREMIUM OTP RECEIVED</b>\n"
      f"<b>{esc(c_lbl)}</b> \u2192 <b>{esc(srv_b)}</b>\n\n"
      f"\u23f0 <b>Time:</b> <code>{esc(sms_time)}</code>\n"
      f"<b>Country:</b> {esc(c_lbl)}\n"
      f"\U0001f4f1 <b>Number:</b> <code>{esc(flagged_num)}</code>\n"
      f"\U0001f511 <b>OTP:</b> <code>{esc(otp)}</code> \U0001f496"
      f"{billing_block}\n"
      f"\u2709\ufe0f <b>Message:</b>\n"
      f"{esc(raw_msg)}"
  )


def _otp_dedup_key(item):
  sms_id = item.get("id")
  if sms_id is not None and str(sms_id).strip() != "":
    return f"id:{str(sms_id).strip()}"
  d_num = only_digits(item.get("number"))
  otp_val = extract_otp_code(item)
  msg_val = str(
      item.get("message") or item.get("sms") or item.get("text") or ""
  ).strip()
  return f"num:{d_num}:otp:{otp_val}:msg:{msg_val[:40]}"


def deliver_otp_for_item(item):
  otp_code = extract_otp_code(item)
  if not otp_code:
    return

  dedup_key = _otp_dedup_key(item)
  if dedup_key in delivered_otp_keys:
    return

  digits_num = only_digits(item.get("number"))
  load_store()
  owner_info = store["active_numbers"].get(digits_num)
  markup = build_otp_card_markup(otp_code)

  if owner_info and owner_info.get("user_id"):
    owner_uid = int(owner_info["user_id"])
    price = float(
        owner_info.get("price")
        or SERVICE_PRICES.get(
            str(owner_info.get("service", "")).lower(), OTP_PRICE
        )
    )
    already_charged = bool(owner_info.get("otp_charged", False))
    rem_bal = get_balance(owner_uid)

    dm_preview = format_otp_message(
        item,
        charged_amt=price if not already_charged else 0.0,
        remaining_bal=round(
            max(0.0, rem_bal - (price if not already_charged else 0.0)), 2
        ),
        include_billing=True,
    )
    try:
      bot.send_message(owner_uid, dm_preview, reply_markup=markup)
      dm_sent = True
    except Exception as e:
      print(f"Owner DM send error ({owner_uid}):", e)
      dm_sent = False

    if dm_sent and not already_charged and price > 0:
      new_bal = apply_balance_change(
          owner_uid,
          -price,
          entry_type="otp_charge",
          note=f"+{digits_num} ({owner_info.get('service', '')})",
          record_history=True,
      )
      if new_bal is not None:
        rem_bal = new_bal

      with data_lock:
        if digits_num in store["active_numbers"]:
          store["active_numbers"][digits_num]["otp_charged"] = True
          save_store()

    group_text = format_otp_message(item, include_billing=False)
    if SMS_GROUP_ID:
      try:
        bot.send_message(SMS_GROUP_ID, group_text, reply_markup=markup)
      except Exception as e:
        print("Group OTP send error:", e)
  else:
    group_text = format_otp_message(item, include_billing=False)
    if SMS_GROUP_ID:
      try:
        bot.send_message(SMS_GROUP_ID, group_text, reply_markup=markup)
      except Exception as e:
        print("Group OTP send error:", e)

  delivered_otp_keys.add(dedup_key)
  if len(delivered_otp_keys) > 1000:
    delivered_otp_keys.clear()
    delivered_otp_keys.add(dedup_key)


@bot.callback_query_handler(func=lambda call: call.data.startswith("otp:"))
def on_otp_button(call):
  code = call.data.split(":", 1)[1]
  bot.answer_callback_query(call.id, text=f"OTP: {code}", show_alert=True)


def process_sms_records(records):
  global poller_initialized
  load_store()
  max_id_seen = None

  if not poller_initialized:
    for item in records:
      sms_id = item.get("id")
      if sms_id is not None:
        seen_sms_ids.add(str(sms_id))
        delivered_otp_keys.add(_otp_dedup_key(item))
        try:
          num_id = int(sms_id)
          if max_id_seen is None or num_id > max_id_seen:
            max_id_seen = num_id
        except ValueError:
          pass
    poller_initialized = True
    if max_id_seen is not None:
      store["last_sms_id"] = max_id_seen
      save_store()
    return

  for item in reversed(records):
    sms_id = item.get("id")
    sid_str = str(sms_id) if sms_id is not None else None

    if sid_str and sid_str in seen_sms_ids:
      continue

    deliver_otp_for_item(item)

    if sid_str:
      seen_sms_ids.add(sid_str)
      if len(seen_sms_ids) > 500:
        seen_sms_ids.clear()
        seen_sms_ids.add(sid_str)
      try:
        num_id = int(sms_id)
        if store.get("last_sms_id") is None or num_id > int(
            store["last_sms_id"]
        ):
          store["last_sms_id"] = num_id
          save_store()
      except ValueError:
        pass


def sms_poller():
  load_store()
  while True:
    try:
      since_id = store.get("last_sms_id") if poller_initialized else None
      res = fetch_latest_sms(page=1, limit=50, since_id=since_id)
      records = res.get("data") or []
      process_sms_records(records)

      active_nums = list(store.get("active_numbers", {}).keys())
      if active_nums:
        inbox_res = fetch_random_inbox(active_nums, limit=50)
        inbox_records = inbox_res.get("data") or []
        for item in inbox_records:
          deliver_otp_for_item(item)
    except Exception as e:
      print("SMS Poller network/API error:", e)
    time.sleep(5)


def register_webhooks():
  if not WEBHOOK_BASE_URL:
    return False
  ok_all = True
  for token_val, bot_inst, label in (
      (BOT_TOKEN, bot, "main_bot"),
      (APPROVAL_BOT_TOKEN, approval_bot, "approval_bot"),
  ):
    hook_url = f"{WEBHOOK_BASE_URL}/webhook/{token_val}"
    try:
      bot_inst.remove_webhook()
      kwargs = {"url": hook_url}
      if WEBHOOK_SECRET:
        kwargs["secret_token"] = WEBHOOK_SECRET
      ok = bot_inst.set_webhook(**kwargs)
      print(f"Webhook registered [{label}] -> {hook_url} (ok={ok})")
      ok_all = ok_all and bool(ok)
    except Exception as e:
      print(f"Webhook registration error [{label}]:", e)
      ok_all = False
  return ok_all
