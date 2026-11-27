from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__) 

# --- PUT YOUR OWN HERE ---
VERIFY_TOKEN = "mybot123"
WHATSAPP_TOKEN = "YOUR_WHATSAPP_TOKEN"
PHONE_NUMBER_ID = "YOUR_PHONE_NUMBER_ID"
# -------------------------

def send_whatsapp(to, text):
    url = f"https://graph.facebook.com/v18.0/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text}
    }
    requests.post(url, headers=headers, json=data)

def search_music(query):
    try:
        r = requests.get("https://itunes.apple.com/search", params={"term": query, "media": "music", "limit": 3})
        results = r.json().get("results", [])
        if not results:
            return "I no find that music o. Try another name."
        reply = "🎵 I find these for you:\n\n"
        for s in results:
            reply += f"🎤 {s.get('trackName')} - {s.get('artistName')}\n🔗 {s.get('previewUrl')}\n\n"
        return reply
    except:
        return "Music search get wahala, try again."

def search_video(query):
    # Use YouTube search link - simple and e dey work
    q = query.replace(" ", "+")
    return f"🎬 Video for '{query}':\nhttps://www.youtube.com/results?search_query={q}"

@app.route('/webhook', methods=['GET', 'POST'])
def webhook():
    if request.method == 'GET':
        # For Facebook to verify you
        mode = request.args.get('hub.mode')
        token = request.args.get('hub.verify_token')
        challenge = request.args.get('hub.challenge')
        if mode == 'subscribe' and token == VERIFY_TOKEN:
            return challenge, 200
        return "Verification failed", 403

    if request.method == 'POST':
        data = request.get_json()
        try:
            entry = data['entry'][0]['changes'][0]['value']
            if 'messages' in entry:
                msg = entry['messages'][0]
                sender = msg['from']
                text = msg['text']['body'].lower().strip()

                if text.startswith("music "):
                    query = text.replace("music ", "", 1)
                    send_whatsapp(sender, search_music(query))
                elif text.startswith("video "):
                    query = text.replace("video ", "", 1)
                    send_whatsapp(sender, search_video(query))
                elif text in ["hi", "hello", "hey"]:
                    send_whatsapp(sender, "Sharp! I be your bot 🤖\n\nSend:\n*music davido* - to find music\n*video burna boy* - to find video\nAny other thing - I go reply you")
                else:
                    # Simple AI reply for now
                    send_whatsapp(sender, f"You talk say: '{text}'\n\nI hear you! Send *music + name* or *video + name* make I help you find am.")
        except Exception as e:
            print("Error:", e)
        return jsonify({"status": "ok"}), 200

@app.route('/')
def home():
    return "Bot dey live! ✅"

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
