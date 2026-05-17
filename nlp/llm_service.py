"""
nlp/llm_service.py
──────────────────
LLM integration layer with graceful fallback.

Priority:
  1. Gemini (google-genai) – uses GEMINI_API_KEY + GEMINI_MODEL env vars
  2. Hugging Face InferenceClient – uses HF_TOKEN + HF_MODEL env vars
  3. Graceful fallback – returns best TF-IDF match with an apology note

LLM_PROVIDER env var can be set to "hf" to skip Gemini entirely.
"""

import os
import time
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL   = os.getenv("GEMINI_MODEL", "gemini-2.0-flash").strip()
HF_TOKEN       = os.getenv("HF_TOKEN", "").strip()
HF_MODEL       = os.getenv("HF_MODEL", "HuggingFaceH4/zephyr-7b-beta").strip()
LLM_PROVIDER   = os.getenv("LLM_PROVIDER", "gemini").lower().strip()

# Request timeout (seconds)
REQUEST_TIMEOUT = 30

_SYSTEM_INSTRUCTION = (
    "You are a helpful and friendly customer support assistant. "
    "Answer using the provided knowledge base context. "
    "If the context is insufficient, give the best possible answer "
    "and politely ask for clarification. Keep replies concise."
)


def _build_prompt(question: str, context_items: list[dict], history: list[dict]) -> str:
    """Construct the full prompt including context and conversation history."""

    ctx_lines = []
    for i, item in enumerate(context_items, 1):
        ctx_lines.append(f"  [{i}] Q: {item['question']}\n      A: {item['answer']}")
    context_block = "\n".join(ctx_lines) if ctx_lines else "  (no context available)"

    history_lines = []
    for turn in history[-3:]:  # last 3 turns only
        history_lines.append(f"  User: {turn.get('user', '')}")
        history_lines.append(f"  Bot:  {turn.get('bot', '')}")
    history_block = "\n".join(history_lines) if history_lines else "  (new conversation)"

    prompt = (
        f"=== Knowledge Base Context ===\n{context_block}\n\n"
        f"=== Recent Conversation ===\n{history_block}\n\n"
        f"=== Customer Question ===\n{question}\n\n"
        "Please provide a concise and helpful answer:"
    )
    return prompt


# ── Gemini ────────────────────────────────────────────────────────────────────
def _call_gemini(prompt: str) -> str:
    """Call Gemini API with timeout and error handling."""
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=GEMINI_API_KEY)
        
        # Call with timeout
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=_SYSTEM_INSTRUCTION,
                max_output_tokens=512,
                temperature=0.4,
            ),
        )
        
        # Validate response
        if not response or not hasattr(response, 'text'):
            print("[llm] Gemini returned empty response")
            return None
            
        text = response.text.strip() if response.text else None
        if not text:
            print("[llm] Gemini returned empty text")
            return None
            
        return text
        
    except TimeoutError:
        print("[llm] Gemini request timeout")
        return None
    except Exception as e:
        print(f"[llm] Gemini error: {type(e).__name__}: {str(e)[:100]}")
        return None


# ── Hugging Face ──────────────────────────────────────────────────────────────
def _call_hf(prompt: str) -> str:
    """Call Hugging Face InferenceClient with timeout and error handling."""
    try:
        from huggingface_hub import InferenceClient

        client = InferenceClient(model=HF_MODEL, token=HF_TOKEN, timeout=REQUEST_TIMEOUT)
        full_prompt = f"{_SYSTEM_INSTRUCTION}\n\n{prompt}"
        result = client.text_generation(
            full_prompt,
            max_new_tokens=512,
            temperature=0.4,
            stop_sequences=["==="],
        )
        
        # Validate response
        if not result:
            print("[llm] Hugging Face returned empty response")
            return None
            
        text = result.strip() if isinstance(result, str) else str(result).strip()
        if not text:
            print("[llm] Hugging Face returned empty text")
            return None
            
        return text
        
    except TimeoutError:
        print("[llm] Hugging Face request timeout")
        return None
    except Exception as e:
        print(f"[llm] Hugging Face error: {type(e).__name__}: {str(e)[:100]}")
        return None


# ── Public API ────────────────────────────────────────────────────────────────
def get_answer(question: str, context_items: list[dict], history: list[dict]) -> str:
    """
    Generate an LLM-powered answer using context and history.

    Falls back gracefully if API keys are missing or calls fail.
    Returns a string answer or a graceful fallback.
    """
    if not question or not isinstance(question, str):
        return "I didn't catch that. Could you please rephrase your question?"
    
    prompt = _build_prompt(question, context_items, history)

    # ---- Try Gemini ---------------------------------------------------------
    if LLM_PROVIDER != "hf" and GEMINI_API_KEY:
        try:
            print(f"[llm] Attempting Gemini ({GEMINI_MODEL})…")
            answer = _call_gemini(prompt)
            if answer:
                print("[llm] ✓ Gemini succeeded")
                return answer
        except Exception as e:
            print(f"[llm] ✗ Gemini failed unexpectedly: {e}")

    # ---- Try Hugging Face ---------------------------------------------------
    if HF_TOKEN:
        try:
            print(f"[llm] Attempting Hugging Face ({HF_MODEL})…")
            answer = _call_hf(prompt)
            if answer:
                print("[llm] ✓ Hugging Face succeeded")
                return answer
        except Exception as e:
            print(f"[llm] ✗ Hugging Face failed unexpectedly: {e}")

    # ---- Graceful degradation -----------------------------------------------
    print("[llm] All LLM providers exhausted, using TF-IDF fallback")
    
    if context_items and len(context_items) > 0:
        best = context_items[0].get("answer", "")
        if best:
            return best

    return (
        "I apologize, I'm unable to process your request at this moment. "
        "Please try again in a moment or contact our support team for immediate assistance."
    )
