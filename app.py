# ==================================================
# ⚡ FREE FIRE SPAM GRAVE PROJECT (API + FLASK) ⚡
# ==================================================

from flask import Flask, request, jsonify
import json, os, threading, time, requests
from byte import Encrypt_ID, encrypt_api

# ------------------------------
# 🔹 إعدادات
# ------------------------------
MA9BARA_FILE = "ma9bara.json"
TOKEN_REFRESH_INTERVAL = 300  # كل 5 دقائق
JwT_tokw = None

# ------------------------------
# 🔹 حفظ الأيديات في ملف JSON
# ------------------------------
if not os.path.exists(MA9BARA_FILE):
    with open(MA9BARA_FILE, "w", encoding="utf-8") as f:
        json.dump([], f, ensure_ascii=False, indent=2)

def save_to_ma9bara(player_id: str):
    try:
        with open(MA9BARA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        data.append(player_id)
        with open(MA9BARA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("❌ خطأ في الحفظ:", e)

# ------------------------------
# 🔹 جلب التوكن
# ------------------------------
def fetch_token():
    """جلب التوكن"""
    global JwT_tokw
    url = "https://jwt-gen-api-v2.onrender.com/token?uid=4154497150&password=8FF1A1EFF82EBBD148E3A05BF5718AC75DA281DEB82972FF83B29F9FE4BC696C"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            JwT_tokw = data.get("token", "").strip()
            print("🔑 تم جلب التوكن:", JwT_tokw[:30], "...")
            threading.Timer(TOKEN_REFRESH_INTERVAL, fetch_token).start()
            return True
        else:
            print("⚠️ فشل جلب التوكن:", response.text)
    except Exception as e:
        print(f"❌ خطأ في جلب التوكن: {e}")
    return False

# ------------------------------
# 🔹 إرسال طلب صداقة
# ------------------------------
def request_add_friend(player_id):
    if not JwT_tokw and not fetch_token():
        return False, "🚫 التوكن غير متاح حالياً."

    try:
        encrypted_id = Encrypt_ID(player_id)
        payload = f"08a7c4839f1e10{encrypted_id}1801"
        payload_bytes = bytes.fromhex(encrypt_api(payload))

        url = "https://clientbp.ggblueshark.com/RequestAddingFriend"
        headers = {
            "Authorization": f"Bearer {JwT_tokw}",
            "X-Unity-Version": "2018.4.11f1",
            "X-GA": "v1 1",
            "ReleaseVersion": "OB50",
            "Content-Type": "application/x-www-form-urlencoded",
            "Content-Length": str(len(payload_bytes)),
            "User-Agent": "Dalvik/2.1.0 (Linux; Android 9)",
            "Connection": "close",
        }
        response = requests.post(url, headers=headers, data=payload_bytes)
        return (response.status_code == 200), response.text
    except Exception as e:
        return False, f"خطأ: {e}"

# ------------------------------
# 🔹 إزالة صديق
# ------------------------------
def remove_friend(player_id):
    if not JwT_tokw and not fetch_token():
        return False, "🚫 التوكن غير متاح حالياً."
    try:
        encrypted_id = Encrypt_ID(player_id)
        payload = f"08a7c4839f1e10{encrypted_id}1801"
        payload_bytes = bytes.fromhex(encrypt_api(payload))

        url = "https://clientbp.ggblueshark.com/RemoveFriend"
        headers = {
            "Authorization": f"Bearer {JwT_tokw}",
            "X-Unity-Version": "2018.4.11f1",
            "X-GA": "v1 1",
            "ReleaseVersion": "OB50",
            "Content-Type": "application/x-www-form-urlencoded",
            "Content-Length": str(len(payload_bytes)),
            "User-Agent": "Dalvik/2.1.0 (Linux; Android 9)",
            "Connection": "close",
        }
        response = requests.post(url, headers=headers, data=payload_bytes)
        return (response.status_code == 200), response.text
    except Exception as e:
        return False, f"خطأ: {e}"

# ------------------------------
# 🔹 منطق "مقبرة سبام"
# ------------------------------
def spam_grave(player_id, duration_min: int):
    save_to_ma9bara(player_id)
    end_time = time.time() + duration_min * 60

    pattern = [
        "send", "remove", "remove", "send",
        "send", "remove", "send", "remove",
        "remove", "send", "send", "remove",
        "send", "remove", "remove", "send",
        "send", "remove", "remove", "send"
    ]

    while time.time() < end_time:
        for action in pattern:
            if action == "send":
                request_add_friend(player_id)
            else:
                remove_friend(player_id)
        time.sleep(0.025)  # ≈ 40 مرة بالثانية

# ------------------------------
# 🔹 Flask API
# ------------------------------
app = Flask(__name__)

@app.route("/graved", methods=["POST"])
def graved():
    data = request.json
    player_id = str(data.get("player_id", "")).strip()
    duration = int(data.get("duration", 1))

    if not player_id:
        return jsonify({"status": "error", "msg": "❌ ID غير صالح"}), 400

    threading.Thread(target=spam_grave, args=(player_id, duration)).start()
    return jsonify({
        "status": "ok",
        "msg": f"تم إدخال {player_id} في مقبرة سبام لمدة {duration} دقيقة 🪦"
    })

# ------------------------------
# 🔹 التشغيل
# ------------------------------
if __name__ == "__main__":
    fetch_token()
    app.run(host="0.0.0.0", port=5000, debug=False)