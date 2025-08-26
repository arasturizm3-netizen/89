from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from datetime import datetime

app = Flask(__name__)
CORS(app)

API_BASE = "https://api-coreprod-cluster6.obus.com.tr/api"
AUTH_HEADER = "Basic MTIzNDU2MHg2NTUwR21STG5QYXJ5bnVt"
API_TOKEN = "J07ybbhXwicJBiFP3LZzmce49vE4AM0jBWViUMgfiuA="

PARTNER_ID = 2006
BRANCH_ID = 37
USER_ID = 330

def get_device_session():
    """Yeni session-id ve device-id almak için çağrı yapar."""
    url = f"{API_BASE}/client/getsession"
    headers = {
        "Authorization": AUTH_HEADER,
        "Content-Type": "application/json"
    }
    payload = {
        "type": 1,
        "connection": {
            "ip-address": "212.156.219.182",
            "port": "5117"
        },
        "browser": {
            "name": "Chrome"
        }
    }
    resp = requests.post(url, headers=headers, json=payload)
    resp.raise_for_status()
    data = resp.json().get("data", {})
    return data.get("session-id"), data.get("device-id")

@app.route("/")
def root():
    return "✅ GPT API sunucusu çalışıyor.", 200

@app.route("/api/satis-iade-ozeti", methods=["POST"])
def satis_iade_ozeti():
    try:
        body = request.json or {}
        start_date = body.get("start_date")
        end_date = body.get("end_date")

        if not start_date or not end_date:
            return jsonify({
                "success": False,
                "error": "Tarih bilgileri eksik",
                "received": body
            }), 400

        # Tarih formatını API'nin istediği gibi ayarla
        start_date_fmt = f"{start_date}T00:00:00"
        end_date_fmt = f"{end_date}T23:59:59"

        # 1. Yeni device-session al
        session_id, device_id = get_device_session()

        # 2. Gerçek API çağrısı
        url = f"{API_BASE}/web/getjourneyticketlist"
        headers = {
            "Authorization": f"Bearer {API_TOKEN}",
            "Content-Type": "application/json",
            "Partner-ID": str(PARTNER_ID),
            "Branch-ID": str(BRANCH_ID),
            "User-ID": str(USER_ID)
        }
        payload = {
            "data": {
                "start-date": start_date_fmt,
                "end-date": end_date_fmt
            },
            "device-session": {
                "session-id": session_id,
                "device-id": device_id
            },
            "token": API_TOKEN,
            "date": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S"),
            "language": "tr-TR"
        }

        resp = requests.post(url, headers=headers, json=payload)
        result = resp.json()
        return jsonify(result)

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500
