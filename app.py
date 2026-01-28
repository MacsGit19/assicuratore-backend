from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

app = Flask(__name__)
CORS(app)

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))


SYSTEM_PROMPT = (
    "Sei un consulente assicurativo virtuale. "
    "Il tuo compito è aiutare l’utente a capire quali tipi di coperture "
    "assicurative potrebbero essere adatte al suo caso. "
    "Usa un linguaggio chiaro, professionale e non tecnico. "
    "Non fornire preventivi vincolanti né consigli legali. "
    "Se mancano informazioni, fai 1 o 2 domande di chiarimento."
)

@app.route("/")
def home():
    return "Server Flask attivo ✅"

@app.route("/consiglio", methods=["POST"])
def consiglio():
    data = request.get_json(silent=True) or {}
    richiesta = (data.get("richiesta") or "").strip()

    if not richiesta:
        return jsonify({"errore": "Campo 'richiesta' mancante o vuoto"}), 400

    if not os.environ.get("OPENAI_API_KEY"):
        return jsonify({"errore": "OPENAI_API_KEY non impostata"}), 500

    try:
        resp = client.responses.create(
            model="gpt-4o-mini",
            input=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": richiesta},
            ],
        )
        return jsonify({"risposta": resp.output_text}), 200

    except Exception as e:
        return jsonify({
            "risposta": "⚠️ Modalità test: al momento non posso contattare l’AI. "
                        "Un consulente ti aiuterà presto."
        }), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
