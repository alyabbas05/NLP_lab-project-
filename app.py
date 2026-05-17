"""
app.py
──────
Flask entry-point for the AI Customer Support Chatbot.

Routes:
  GET  /health  → liveness probe
  GET  /        → chat UI
  POST /chat    → process user message, return bot answer
"""

import os
import sys
from flask import Flask, render_template, request, session, jsonify
from dotenv import load_dotenv

load_dotenv()

# ── App setup ─────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or os.urandom(24)

# Startup diagnostics
print("\n" + "=" * 70)
print("🤖 AI Customer Support Chatbot - Startup")
print("=" * 70)
print(f"Python:        {sys.version}")
print(f"Flask:         {__import__('flask').__version__}")
print(f"Environment:   {os.getenv('LLM_PROVIDER', 'gemini').upper()}")

# Import NLP modules (retriever builds the TF-IDF index on import)
try:
    print("\n[Loading NLP modules...]", flush=True)
    from nlp.retriever import get_top_k_answers
    from nlp.llm_service import get_answer
    print("✓ NLP modules loaded")
except Exception as e:
    print(f"✗ Failed to load NLP modules: {e}", file=sys.stderr)
    sys.exit(1)

print("=" * 70 + "\n")

# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/health")
def health():
    """Liveness check endpoint."""
    return jsonify({
        "status": "ok",
        "message": "Customer Support Chatbot is running.",
        "version": "1.0.0"
    }), 200


@app.route("/")
def index():
    """Serve the chat UI."""
    session.setdefault("history", [])
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    """Process user message and return bot answer."""
    try:
        # Get user message
        user_msg = (request.form.get("msg") or "").strip()
        
        # Validate input
        if not user_msg:
            return jsonify({"answer": "Please type a message first."}), 400
        
        # Security: limit message length
        if len(user_msg) > 500:
            return jsonify({"answer": "Message is too long. Please keep it under 500 characters."}), 400

        # Ensure session history exists
        if "history" not in session:
            session["history"] = []

        try:
            # 1. Retrieve top-3 context items from FAQ dataset
            context_items = get_top_k_answers(user_msg, k=3)
        except Exception as e:
            print(f"[chat] Retrieval error: {e}")
            context_items = []

        try:
            # 2. Call LLM (Gemini → HF → graceful fallback)
            history = session.get("history", [])
            bot_answer = get_answer(user_msg, context_items, history)
        except Exception as e:
            print(f"[chat] LLM error: {e}")
            bot_answer = (
                "I apologize, I encountered an error processing your request. "
                "Please try again in a moment."
            )

        # Validate bot answer
        if not bot_answer or not isinstance(bot_answer, str):
            bot_answer = "I'm having trouble generating a response. Please try again."

        # 3. Update session history (keep last 5 turns to avoid cookie overflow)
        history = session.get("history", [])
        history.append({"user": user_msg, "bot": bot_answer})
        session["history"] = history[-5:]
        session.modified = True

        return jsonify({"answer": bot_answer}), 200

    except Exception as e:
        print(f"[chat] Unexpected error: {e}")
        return jsonify({
            "answer": "An unexpected error occurred. Please try again."
        }), 500


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    print(f"🚀 Starting server on http://127.0.0.1:{int(os.environ.get('PORT', 5000))}")
    if debug:
        print("⚠️  DEBUG MODE ENABLED - For development only!\n")
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=debug)
