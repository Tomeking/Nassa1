import asyncio
import websockets
import json
import ssl
import google.generativeai as genai
import os
from handlers import (
    handle_ads_submission, handle_security_report, handle_emergency,
    handle_auto_repost_enable, handle_question, detect_unsafe_link
)
from config import GEMINI_API_KEY, WHATABOT_API_KEY, PHONE_NUMBER
from database import get_session, User

# TEST MODE
TEST_MODE = os.getenv('TEST_MODE', 'False').lower() == 'true'
TEST_CHAT_ID = os.getenv('TEST_CHAT_ID', PHONE_NUMBER)
PRODUCTION_MODE = os.getenv('PRODUCTION_MODE', 'False').lower() == 'true'

model = None

async def main():
    print(f"\n{'='*50}")
    print(f"TEST MODE: {TEST_MODE}")
    print(f"PRODUCTION MODE: {PRODUCTION_MODE}")
    print(f"Test Chat ID: {TEST_CHAT_ID}")
    print(f"{'='*50}\n")
    
    configure_geminiai()
    client = WhatabotRealtimeClient()
    await client.run_websocket()

def configure_geminiai():
    global model
    genai.configure(api_key=GEMINI_API_KEY)
    generation_config = {
        "temperature": 1,
        "top_p": 0.95,
        "top_k": 64,
        "max_output_tokens": 100,
        "response_mime_type": "text/plain",
    }
    safety_settings = [
        {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
        {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
        {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
        {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    ]
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        generation_config=generation_config,
        safety_settings=safety_settings
    )

def predict(prompt):
    prompt_parts = [f'input: {prompt}', "output: "]
    if model:
        response = model.generate_content(prompt_parts)
        return response.text
    return "Gemini not initialized"

class WhatabotRealtimeClient:
    def __init__(self):
        self.api_key = WHATABOT_API_KEY
        self.chat_id = PHONE_NUMBER
        self.url = "wss://api.whatabot.io/realtimeMessages"
        self.connect_message = json.dumps({"protocol": "json", "version": 1}) + '\u001e'

    async def run_websocket(self):
        while True:
            try:
                async with websockets.connect(
                        self.url,
                        extra_headers={
                            "x-api-key": self.api_key,
                            "x-chat-id": self.chat_id,
                            "x-platform": "whatsapp"
                        },
                        ssl=ssl.create_default_context()
                ) as ws:
                    await ws.send(self.connect_message)
                    print("✅ Connected to Whatabot")
                    async for message in ws:
                        await self.receive_message(ws, message)
            except Exception as ex:
                print("❌ ERROR:", ex)
            print("🔄 Reconnecting...")
            await asyncio.sleep(20)

    async def receive_message(self, ws, message):
        try:
            message = message.rstrip('\u001e')
            json_message = json.loads(message)
            arguments_array = json_message.get("arguments")
            message_target = json_message.get("target")

            if message_target == "ReceiveMessage" and arguments_array:
                user_message = arguments_array[0]
                sender_phone = arguments_array[1] if len(arguments_array) > 1 else "unknown"
                
                print(f"📨 {sender_phone}: {user_message}")

                # ===== TEST MODE CHECK =====
                if TEST_MODE:
                    if sender_phone != TEST_CHAT_ID:
                        print(f"⏭️ TEST MODE: Message from {sender_phone} (not {TEST_CHAT_ID}) - IGNORED")
                        return
                    print(f"✅ TEST MODE: Message accepted from {sender_phone}")
                
                # ===== PRODUCTION MODE CHECK =====
                if PRODUCTION_MODE and sender_phone == TEST_CHAT_ID:
                    print(f"⏭️ PRODUCTION MODE: Ignoring test chat {sender_phone}")
                    return

                response = await self.route_command(user_message, sender_phone)

                if response:
                    response_message = json.dumps({
                        "type": 1, 
                        "target": "SendMessage", 
                        "arguments": [response]
                    }) + '\u001e'
                    await ws.send(response_message)
                    print(f"✅ Sent: {response[:50]}...")
        except json.JSONDecodeError:
            print("❌ Parse error")
        except Exception as ex:
            print("❌ Error:", ex)

    async def route_command(self, text: str, sender_phone: str):
        """Route messages to handlers"""
        
        # Security checks
        is_unsafe, url = detect_unsafe_link(text)
        if is_unsafe:
            return f"⚠️ Suspicious link ({url}). Always verify sellers. Stay safe!"
        
        # Command routing
        if text.startswith('@ads'):
            return await handle_ads_submission(sender_phone, "Product", 0.0, "Use @ads with details", "General")
        elif text.startswith('@security') or 'scammed' in text.lower():
            return await handle_security_report(sender_phone, 0.0, "Unknown", "Unknown", "Unknown", text)
        elif '@being robbed' in text.lower() or '@im stranded' in text.lower():
            return await handle_emergency(sender_phone, "Emergency", "Pending", text)
        elif text.startswith('@auto post'):
            return await handle_auto_repost_enable(sender_phone, 1)
        elif text.startswith('#question:') or text.startswith('#question '):
            question = text.replace('#question:', '').replace('#question ', '').strip()
            return await handle_question(sender_phone, question)
        else:
            # Default Gemini response
            return predict(text)

if __name__ == "__main__":
    asyncio.run(main())
