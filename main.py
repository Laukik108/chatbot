# app.py
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from dotenv import load_dotenv
import os, datetime, json
import google.generativeai as genai

# Load env variables
load_dotenv()
app = Flask(__name__)

# Configure Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# ------------------------------------------------------------------
# GEMINI RESPONSE
# ------------------------------------------------------------------
def gemini_reply(query: str, char_limit: int = 500):
    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(
            f"You are a helpful healthcare assistant. "
            f"Answer this question clearly and simply in 5 lines.:\n\n{query}"
        )
        if response and response.text:
            text = response.text.strip()
            return text[:char_limit]   # Trim to fit SMS
    except Exception as e:
        print("Gemini error:", e)
        return None
    return None

# ------------------------------------------------------------------
# LOGGING (optional)
# ------------------------------------------------------------------
def log_incoming(sender: str, body: str, reply: str):
    ts = datetime.datetime.now().isoformat(timespec="seconds")
    entry = {"timestamp": ts, "from": sender, "text": body, "reply": reply}
    with open("chat_log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")

# ------------------------------------------------------------------
# FLASK ROUTE
# ------------------------------------------------------------------
@app.route("/sms", methods=["GET", "POST"])
def sms_reply():
    if request.method == "GET":
        return "<h3>HealthBot Gemini API running. Send a POST with 'Body' to test.</h3>"

    sender = request.values.get("From", "unknown")
    body = request.values.get("Body", "").strip()

    answer = gemini_reply(body)
    if not answer:
        answer = "Sorry, I couldn’t generate an answer. Please try again."

    log_incoming(sender, body, answer)

    resp = MessagingResponse()
    resp.message(answer)
    return str(resp)

# ------------------------------------------------------------------
# LOCAL RUN
# ------------------------------------------------------------------
if __name__ == "__main__":
    print("💡 Gemini Health-Bot running on http://127.0.0.1:5000/sms")
    app.run(debug=True, port=5000)
