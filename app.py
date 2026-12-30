import asyncio
import io
import edge_tts
from flask import Flask, request, send_file
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ভয়েস অপশন: "bn-IN-TanishaaNeural" (ভারতীয় বাংলা) অথবা "bn-BD-NabanitaNeural" (বাংলাদেশি বাংলা)
VOICE = "bn-IN-TanishaaNeural"


async def make_audio(text):
    # rate="-5%" দিয়ে কথা একটু ধীরে ও স্মুথ করা হয়েছে, pitch="+2Hz" দিয়ে একটু মিষ্টি করা হয়েছে
    communicate = edge_tts.Communicate(
        text,
        VOICE,
        rate="-5%",
        pitch="+2Hz"
    )
    buf = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            buf.write(chunk["data"])
    buf.seek(0)
    return buf


@app.route("/")
def home():
    return "Sitara Voice API is running!"


@app.route("/tts", methods=["POST"])
def tts():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return {"error": "No text provided"}, 400
    audio_buf = asyncio.run(make_audio(text))
    return send_file(audio_buf, mimetype="audio/mpeg")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
