
import os
import requests
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

# تحميل إعدادات المشروع من ملف .env
load_dotenv()

# إنشاء تطبيق Flask
app = Flask(__name__)

# قراءة رابط n8n
N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "").strip()


# عرض الصفحة الرئيسية
@app.route("/")
def home():
    return render_template("index.html")


# استقبال رسائل المستخدم والتواصل مع n8n
@app.route("/api/chat", methods=["POST"])
def chat():

    # قراءة الرسالة وسجل المحادثة
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    history = data.get("history") or []

    # التحقق من وجود رسالة
    if not message:
        return jsonify({"reply": "Please type a message first."}), 400

    # التحقق من إعداد رابط Webhook
    if not N8N_WEBHOOK_URL:
        print("ERROR: N8N_WEBHOOK_URL is missing.")
        return jsonify({"reply": "n8n URL is not configured."}), 500

    try:
        # إرسال البيانات إلى n8n
        response = requests.post(
            N8N_WEBHOOK_URL,
            json={
                "message": message,
                "history": history
            },
            timeout=45
        )

        # طباعة تفاصيل الرد القادم من n8n
        print("\n========== N8N DEBUG ==========")
        print("Status:", response.status_code)
        print("Content-Type:", response.headers.get("Content-Type"))
        print("Response Body:", repr(response.text))
        print("================================\n")

        # التأكد من نجاح طلب HTTP
        response.raise_for_status()

        # التأكد من أن n8n أرسل محتوى
        if not response.text.strip():
            raise ValueError("n8n returned an empty response.")

        # تحويل الرد إلى JSON
        result = response.json()

        # استخراج الرد من الحقول المحتملة
        reply = (
            result.get("reply")
            or result.get("output")
            or result.get("text")
            or result.get("message")
        )

        # التعامل مع الرد إذا كان كائناً
        if isinstance(reply, dict):
            reply = reply.get("text") or str(reply)

        # التحقق من وجود نص الرد
        if not reply:
            print("ERROR: Reply field was not found.")
            return jsonify({
                "reply": "n8n responded, but no reply field was found."
            }), 502

        # إرسال الرد إلى واجهة الموقع
        return jsonify({"reply": str(reply)})

    except ValueError as error:
        # معالجة الرد الفارغ أو غير المتوقع
        print("RESPONSE ERROR:", str(error))
        return jsonify({
            "reply": "n8n returned an empty or invalid response."
        }), 502

    except requests.exceptions.JSONDecodeError:
        # معالجة الرد الذي ليس بصيغة JSON
        app.logger.exception("n8n returned invalid JSON")
        return jsonify({
            "reply": "n8n returned an invalid JSON response."
        }), 502

    except requests.exceptions.Timeout:
        # معالجة انتهاء مهلة الاتصال
        app.logger.exception("Connection timed out")
        return jsonify({
            "reply": "Connection to n8n timed out."
        }), 502

    except requests.exceptions.RequestException:
        # معالجة أخطاء الاتصال وطلبات HTTP
        app.logger.exception("Error connecting to n8n")
        return jsonify({
            "reply": "Could not connect to n8n."
        }), 502

    except Exception:
        # معالجة أي خطأ غير متوقع
        app.logger.exception("Unexpected error")
        return jsonify({
            "reply": "An unexpected error occurred."
        }), 500


# تشغيل السيرفر المحلي
if __name__ == "__main__":
    app.run(debug=True)
