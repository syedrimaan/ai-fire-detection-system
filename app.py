from flask import Flask, jsonify, request
import os
from green_api_notifier import GreenApiNotifier

app = Flask(__name__)

# Global Green API Notifier Instance with 3 Default Target Numbers
whatsapp_notifier = GreenApiNotifier(
    id_instance=os.getenv("GREEN_API_ID_INSTANCE", "YOUR_GREEN_API_ID_INSTANCE"),
    api_token_instance=os.getenv("GREEN_API_TOKEN_INSTANCE", "YOUR_GREEN_API_TOKEN_INSTANCE"),
    recipient_phones="+91XXXXXXXXXX",
    cooldown_seconds=30
)


@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type,Authorization'
    response.headers['Access-Control-Allow-Methods'] = 'GET,POST,OPTIONS'
    return response

@app.route('/')
def home():
    return jsonify({
        "status": "AI Fire Detection & Green API WhatsApp Alert Server Running",
        "green_api_configured": whatsapp_notifier.is_configured(),
        "target_chats": whatsapp_notifier.chat_ids
    })

@app.route('/health')
def health():
    return jsonify({"status": "healthy"})

@app.route('/api/send-whatsapp-alert', methods=['POST'])
def send_whatsapp_alert():
    """
    HTTP Endpoint to trigger WhatsApp Fire Alert to multiple numbers via Green API
    Expected JSON Body:
    {
        "idInstance": "YOUR_GREEN_API_ID_INSTANCE", (optional)
        "apiTokenInstance": "28e57...", (optional)
        "phoneNumbers": "+91XXXXXXXXXX, +919876543210, +919123456789", (optional)
        "location": "Warehouse Zone 2",
        "confidence": 95,
        "customMessage": "Custom alert text" (optional)
    }
    """
    data = request.get_json(silent=True) or {}
    
    phones = data.get("phoneNumbers") or data.get("phoneNumber") or whatsapp_notifier.chat_ids
    id_inst = data.get("idInstance") or whatsapp_notifier.id_instance
    api_token = data.get("apiTokenInstance") or whatsapp_notifier.api_token_instance
    location = data.get("location", "Camera Stream 1")
    confidence = data.get("confidence", 95)
    custom_msg = data.get("customMessage")

    notifier = GreenApiNotifier(
        id_instance=id_inst,
        api_token_instance=api_token,
        recipient_phones=phones,
        cooldown_seconds=30
    )

    success, res_data = notifier.send_fire_alert(
        location=location,
        confidence=confidence,
        custom_message=custom_msg
    )

    if success:
        return jsonify({"success": True, "details": res_data})
    else:
        return jsonify({"success": False, "reason": res_data}), 400

@app.route('/api/edit-whatsapp-message', methods=['POST'])
def edit_whatsapp_message():
    """
    HTTP Endpoint to edit an already sent WhatsApp message via Green API
    Expected JSON Body:
    {
        "chatId": "91XXXXXXXXXX@c.us",
        "idMessage": "BAE5F...",
        "newMessage": "Updated edited message text",
        "idInstance": "YOUR_GREEN_API_ID_INSTANCE", (optional)
        "apiTokenInstance": "28e57..." (optional)
    }
    """
    data = request.get_json(silent=True) or {}
    chat_id = data.get("chatId")
    id_message = data.get("idMessage")
    new_message = data.get("newMessage") or data.get("message")
    id_inst = data.get("idInstance") or whatsapp_notifier.id_instance
    api_token = data.get("apiTokenInstance") or whatsapp_notifier.api_token_instance

    if not chat_id or not id_message or not new_message:
        return jsonify({"success": False, "reason": "Missing chatId, idMessage, or newMessage"}), 400

    notifier = GreenApiNotifier(
        id_instance=id_inst,
        api_token_instance=api_token
    )

    success, res_data = notifier.edit_sent_message(
        chat_id=chat_id,
        id_message=id_message,
        new_message=new_message
    )

    if success:
        return jsonify({"success": True, "details": res_data})
    else:
        return jsonify({"success": False, "reason": res_data}), 400

if __name__ == '__main__':
    print("[FLASK SERVER] Starting AI Fire Detection & Green API Server on port 5000...")
    app.run(host='0.0.0.0', port=5000, debug=True)
