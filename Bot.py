
import os
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "bait_verify_2024")
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN", "")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID", "1239168345951429")
WABA_ID = "3802133333267209"

@app.route("/")
def home():
    return "Bait Al Makmorah Bot is running ✅"

@app.route("/webhook", methods=["GET"])
def verify_webhook():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if mode == "subscribe" and token == VERIFY_TOKEN:
        print("WEBHOOK VERIFIED")
        return challenge, 200
    return "Verification failed", 403

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json()
    print("Incoming:", data)
    try:
        if data.get("object") == "whatsapp_business_account":
            for entry in data.get("entry", []):
                for change in entry.get("changes", []):
                    value = change.get("value", {})
                    messages = value.get("messages", [])
                    for msg in messages:
                        from_num = msg["from"]
                        msg_type = msg.get("type")
                        text = ""
                        if msg_type == "text":
                            text = msg["text"]["body"]
                        send_reply(from_num, text)
    except Exception as e:
        print("Error:", e)
    return "OK", 200

def send_reply(to, incoming_text):
    url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # رسالة ترحيبية ذكية
    lower = incoming_text.lower() if incoming_text else ""
    if "مرحبا" in lower or "السلام" in lower or "hi" in lower or "hello" in lower:
        reply = "أهلاً وسهلاً في بيت المكمورة 🏡\n\nكيف بقدر أساعدك؟\n1️⃣ قائمة الطعام\n2️⃣ الحجز\n3️⃣ الموقع"
    elif "منيو" in lower or "قائمة" in lower or "menu" in lower:
        reply = "📜 قائمة بيت المكمورة:\n\n🥘 المنسف - 8 دنانير\n🍗 المسخن - 6 دنانير\n🥗 السلطات - 3 دنانير\n\nللطلب ابعت *طلب*"
    elif "حجز" in lower or "booking" in lower:
        reply = "للحجز 🗓️\nابعت:\n- التاريخ\n- عدد الأشخاص\n- الوقت\n\nوراح نأكدلك الحجز فوراً!"
    else:
        reply = f"وصلتني رسالتك: {incoming_text}\n\nشكراً لتواصلك مع بيت المكمورة ❤️\nسأرد عليك قريباً أو اتصل 0798858092"

    data = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": reply}
    }
    r = requests.post(url, headers=headers, json=data)
    print("Send status:", r.status_code, r.text)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
