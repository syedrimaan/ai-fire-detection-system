"""
GREEN API WhatsApp Notifier Module for AI Fire Detection System
Sends automated high-priority WhatsApp alerts to multiple numbers at once when fire is detected.
Uses Python Standard Library (urllib) - zero external dependencies required!
Includes built-in cooldown mechanism to prevent spamming.
"""

import json
import time
import os
import urllib.request
import urllib.parse
import urllib.error

class GreenApiNotifier:
    def __init__(self, id_instance=None, api_token_instance=None, recipient_phones=None, cooldown_seconds=30):
        """
        Initialize Green API WhatsApp Notifier supporting multiple target phone numbers.
        
        :param id_instance: Green API Instance ID
        :param api_token_instance: Green API Token Instance
        :param recipient_phones: String (comma-separated), List of strings, or single phone string
        :param cooldown_seconds: Minimum seconds between alert dispatches (default: 30s)
        """
        self.id_instance = id_instance or os.getenv("GREEN_API_ID_INSTANCE", "YOUR_GREEN_API_ID_INSTANCE")
        self.api_token_instance = api_token_instance or os.getenv("GREEN_API_TOKEN_INSTANCE", "YOUR_GREEN_API_TOKEN_INSTANCE")
        self.cooldown_seconds = cooldown_seconds
        self.last_sent_time = 0
        self.chat_ids = []
        
        default_phones = recipient_phones or os.getenv("GREEN_API_RECIPIENT_PHONES", "+91XXXXXXXXXX")
        self.set_recipients(default_phones)


    def set_recipients(self, phone_input):
        """
        Formats multiple phone numbers into Green API chatId format: XXXXXXXXXXXX@c.us
        Accepts list of strings or comma-separated string.
        """
        self.chat_ids = []
        if isinstance(phone_input, str):
            phones = [p.strip() for p in phone_input.split(',') if p.strip()]
        elif isinstance(phone_input, list):
            phones = phone_input
        else:
            phones = []

        for p in phones:
            clean_phone = ''.join(filter(str.isdigit, str(p)))
            if clean_phone and len(clean_phone) >= 10:
                chat_id = f"{clean_phone}@c.us"
                if chat_id not in self.chat_ids:
                    self.chat_ids.append(chat_id)

    def is_configured(self):
        """Check if required Green API credentials and at least one chat ID are present"""
        return bool(self.id_instance and self.api_token_instance and len(self.chat_ids) > 0)

    def send_fire_alert(self, location="Laptop Camera", confidence=95, custom_message=None, recipient_phones=None):
        """
        Send WhatsApp Fire Alert message to target configured numbers at once.
        
        :param location: Location string where fire was detected
        :param confidence: AI/OpenCV confidence percentage (0-100)
        :param custom_message: Optional custom text override
        :param recipient_phones: Optional override phone list or string
        :return: (success: bool, response_dict: dict)
        """
        if recipient_phones:
            self.set_recipients(recipient_phones)

        if not self.is_configured():
            err_msg = "Green API credentials not fully configured or no recipient numbers provided."
            print(f"[GREEN-API WARNING] {err_msg}")
            return False, {"error": err_msg}

        now = time.time()
        time_since_last = now - self.last_sent_time
        if time_since_last < self.cooldown_seconds:
            remaining = int(self.cooldown_seconds - time_since_last)
            reason = f"Alert throttled due to active cooldown ({remaining}s remaining)."
            print(f"[GREEN-API THROTTLED] {reason}")
            return False, {"reason": reason}

        url = f"https://api.green-api.com/waInstance{self.id_instance}/sendMessage/{self.api_token_instance}"
        timestamp_str = time.strftime('%Y-%m-%d %H:%M:%S')

        # Clean, simple 4-5 line non-technical paragraph format
        if custom_message:
            message = custom_message
        else:
            message = (
                f"🚨 *EMERGENCY FIRE ALERT*\n\n"
                f"A fire has been detected on {timestamp_str}.\n"
                f"Please inspect the area immediately and ensure safety protocols are followed.\n"
                f"If flames are active, evacuate the building and contact emergency services right away."
            )

        results = {}
        overall_success = False

        print(f"\n[GREEN-API DISPATCH] Sending fire alert to {len(self.chat_ids)} numbers simultaneously...")

        for chat_id in self.chat_ids:
            payload = {
                "chatId": chat_id,
                "message": message
            }

            try:
                json_bytes = json.dumps(payload).encode('utf-8')
                req = urllib.request.Request(
                    url,
                    data=json_bytes,
                    headers={'Content-Type': 'application/json'},
                    method='POST'
                )
                with urllib.request.urlopen(req, timeout=10) as resp:
                    res_body = resp.read().decode('utf-8')
                    res_data = json.loads(res_body)

                    if resp.status == 200 and 'idMessage' in res_data:
                        msg_id = res_data.get('idMessage')
                        print(f"  [DELIVERED] Chat ID: {chat_id} | Message ID: {msg_id}")
                        results[chat_id] = {"success": True, "idMessage": msg_id, "chatId": chat_id}
                        overall_success = True
                    else:
                        print(f"  [FAILED] Chat ID: {chat_id} | Response: {res_data}")
                        results[chat_id] = {"success": False, "error": res_data, "chatId": chat_id}
            except Exception as e:
                err_str = str(e)
                print(f"  [EXCEPTION] Chat ID: {chat_id} | Error: {err_str}")
                results[chat_id] = {"success": False, "error": err_str, "chatId": chat_id}

        if overall_success:
            self.last_sent_time = now

        return overall_success, {"recipients_count": len(self.chat_ids), "details": results, "message": message}

    def edit_sent_message(self, chat_id, id_message, new_message):
        """
        Edit an already sent WhatsApp message via Green API editMessage REST endpoint.
        
        :param chat_id: Recipient WhatsApp chat ID e.g. 91XXXXXXXXXX@c.us
        :param id_message: Message ID returned when the message was sent
        :param new_message: Updated message text
        :return: (success: bool, response_dict: dict)
        """
        if not self.id_instance or not self.api_token_instance:
            return False, {"error": "Green API Instance ID and Token are required."}

        # Format chat_id if plain phone number passed
        if not chat_id.endswith('@c.us') and not chat_id.endswith('@g.us'):
            clean_phone = ''.join(filter(str.isdigit, str(chat_id)))
            chat_id = f"{clean_phone}@c.us"

        url = f"https://api.green-api.com/waInstance{self.id_instance}/editMessage/{self.api_token_instance}"
        payload = {
            "chatId": chat_id,
            "idMessage": id_message,
            "message": new_message
        }

        try:
            json_bytes = json.dumps(payload).encode('utf-8')
            req = urllib.request.Request(
                url,
                data=json_bytes,
                headers={'Content-Type': 'application/json'},
                method='POST'
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                res_body = resp.read().decode('utf-8')
                res_data = json.loads(res_body)
                print(f"[GREEN-API EDIT MESSAGE] Chat ID: {chat_id} | Msg ID: {id_message} | Resp: {res_data}")
                return True, res_data
        except Exception as e:
            err_str = str(e)
            print(f"[GREEN-API EDIT EXCEPTION] Chat ID: {chat_id} | Error: {err_str}")
            return False, {"error": err_str}

    def send_fire_snapshot(self, image_path, caption="🔥 Fire Snapshot Alert"):
        """
        Upload and send a frame screenshot of the detected fire to all WhatsApp numbers via Green API.
        """
        if not self.is_configured() or not os.path.exists(image_path):
            return False, {"error": "Not configured or snapshot file missing"}

        url = f"https://api.green-api.com/waInstance{self.id_instance}/sendFileByUpload/{self.api_token_instance}"
        results = {}

        try:
            boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
            filename = os.path.basename(image_path)
            
            with open(image_path, 'rb') as f:
                img_data = f.read()

            for chat_id in self.chat_ids:
                body = []
                body.append(f'--{boundary}'.encode('utf-8'))
                body.append(f'Content-Disposition: form-data; name="chatId"'.encode('utf-8'))
                body.append(b'')
                body.append(chat_id.encode('utf-8'))

                body.append(f'--{boundary}'.encode('utf-8'))
                body.append(f'Content-Disposition: form-data; name="caption"'.encode('utf-8'))
                body.append(b'')
                body.append(caption.encode('utf-8'))

                body.append(f'--{boundary}'.encode('utf-8'))
                body.append(f'Content-Disposition: form-data; name="file"; filename="{filename}"'.encode('utf-8'))
                body.append(b'Content-Type: image/jpeg')
                body.append(b'')
                body.append(img_data)
                body.append(f'--{boundary}--'.encode('utf-8'))

                payload_bytes = b'\r\n'.join(body)

                req = urllib.request.Request(
                    url,
                    data=payload_bytes,
                    headers={'Content-Type': f'multipart/form-data; boundary={boundary}'},
                    method='POST'
                )
                with urllib.request.urlopen(req, timeout=15) as resp:
                    res_body = resp.read().decode('utf-8')
                    res_data = json.loads(res_body)
                    if resp.status == 200 and 'idMessage' in res_data:
                        print(f"  [SNAPSHOT SENT] Chat ID: {chat_id}")
                        results[chat_id] = {"success": True, "idMessage": res_data.get('idMessage')}

                    else:
                        results[chat_id] = {"success": False, "error": res_data}
            return True, results
        except Exception as e:
            print(f"[GREEN-API EXCEPTION] Snapshot upload failed: {e}")
            return False, {"error": str(e)}


# Standalone Multi-Number Test Script
if __name__ == '__main__':
    print("=" * 60)
    print("Green API WhatsApp Notifier Multi-Number Test Tool")
    print("=" * 60)
    
    # Credentials & 3 Recipient Numbers
    TEST_ID_INSTANCE = "YOUR_GREEN_API_ID_INSTANCE"
    TEST_API_TOKEN = "YOUR_GREEN_API_TOKEN_INSTANCE"
    
    # 3 target phone numbers
    TEST_PHONES = "+91XXXXXXXXXX"

    notifier = GreenApiNotifier(
        id_instance=TEST_ID_INSTANCE,
        api_token_instance=TEST_API_TOKEN,
        recipient_phones=TEST_PHONES,
        cooldown_seconds=10
    )

    print(f"Notifier configured for {len(notifier.chat_ids)} numbers: {notifier.chat_ids}")
    print("Is configured:", notifier.is_configured())
    print("\nSending simple 4-5 line fire alert to all numbers...")
    
    success, res = notifier.send_fire_alert(location="Main Hall Test", confidence=98)
    print("\nOverall Dispatch Status:", "SUCCESS" if success else "FAILED")
    print("Summary Result:", json.dumps(res, indent=2))
