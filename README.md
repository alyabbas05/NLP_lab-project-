# 🤖 AI Customer Support Chatbot

**An advanced NLP lab project demonstrating retrieval-augmented generation (RAG) using TF-IDF retrieval, Gemini LLM integration, and Flask web deployment.**

This project is production-ready and designed for university NLP presentations, demonstrating real-world conversational AI architecture with graceful fallback mechanisms.

---

## 📋 Quick Overview

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Backend** | Flask + Python | REST API and server |
| **NLP Pipeline** | NLTK + scikit-learn | Text preprocessing & TF-IDF retrieval |
| **Dataset** | Hugging Face Datasets | Customer support FAQs |
| **LLM** | Google Gemini + HF Fallback | Response generation |
| **Frontend** | HTML/CSS/JavaScript | Modern chat UI with glassmorphism |

---

## 🎯 Key Features

✅ **Intelligent Retrieval** – TF-IDF-based cosine similarity matching against FAQ dataset  
✅ **Multi-LLM Support** – Gemini (primary) + Hugging Face (fallback) + TF-IDF (graceful degradation)  
✅ **Automatic Fallback** – Works offline or if APIs unavailable  
✅ **Production-Ready** – Comprehensive error handling, timeouts, and logging  
✅ **Modern UI** – Responsive dark-theme chat interface with animations  
✅ **Session Management** – Conversation history with cookie-safe trimming  
✅ **Real-World Architecture** – Demonstrates RAG pattern used in production AI systems  

---

## 📁 Project Structure

```
NLP_lab-project/
├── app.py                          # Flask server entry point
├── dataset.py                      # Dataset initialization (fallback)
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variable template
├── .gitignore
├── README.md                       # This file
├── data/
│   └── dataset.json                # Auto-saved FAQ backup (Hugging Face)
├── nlp/
│   ├── __init__.py
│   ├── preprocess.py               # NLTK preprocessing pipeline
│   │   - Lowercase, tokenization, stopword removal, lemmatization
│   ├── retriever.py                # TF-IDF retriever with fallback
│   │   - Builds TF-IDF matrix on startup
│   │   - Downloads dataset or uses local cache
│   │   - Falls back to built-in Q/A if offline
│   └── llm_service.py              # LLM integration layer
│       - Gemini API integration with error handling
│       - Hugging Face InferenceClient fallback
│       - Graceful degradation to TF-IDF matches
├── templates/
│   └── index.html                  # Chat UI (Jinja2 template)
└── static/
    ├── style.css                   # Premium dark glassmorphism design
    └── script.js                   # Chat logic & error handling
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- pip or conda
- Internet access (first run only for dataset download)

### 1. Clone & Navigate

```bash
cd NLP_lab-project
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- **Flask** – Web framework
- **scikit-learn** – TF-IDF vectorizer
- **nltk** – Text preprocessing
- **pandas** – Data manipulation
- **datasets** – Hugging Face dataset loader
- **google-genai** – Gemini API
- **huggingface_hub** – HF inference client
- **python-dotenv** – Environment variable management

### 4. Configure Environment

```bash
# Copy template
cp .env.example .env

# Or on Windows:
copy .env.example .env
```

Then edit `.env` with your API keys:

```env
# Required for Gemini (primary)
GEMINI_API_KEY=your_actual_gemini_api_key_here
GEMINI_MODEL=gemini-2.0-flash

# Optional for Hugging Face (fallback)
HF_TOKEN=your_huggingface_token_here
HF_MODEL=HuggingFaceH4/zephyr-7b-beta

# LLM provider ("gemini" or "hf")
LLM_PROVIDER=gemini

# Flask session key (any random string)
FLASK_SECRET_KEY=your-random-secret-key-here
```

### 5. Run the Application

```bash
python app.py
```

You should see startup diagnostics:
```
======================================================================
🤖 AI Customer Support Chatbot - Startup
======================================================================
Python:        3.10.x ...
Flask:         2.3.x
Environment:   GEMINI
✓ NLP modules loaded
======================================================================

🚀 Starting server on http://127.0.0.1:5000
```

### 6. Open in Browser

Navigate to **http://127.0.0.1:5000** and start chatting!

---

## ⚙️ Configuration Guide

### LLM Provider Selection

| Scenario | Configuration | Behavior |
|----------|---------------|----------|
| **Production** | `LLM_PROVIDER=gemini` + `GEMINI_API_KEY` | Uses Gemini, falls back to HF, then TF-IDF |
| **Fallback Only** | `LLM_PROVIDER=hf` + `HF_TOKEN` | Skips Gemini, uses HF, then TF-IDF |
| **Offline Demo** | No API keys | Uses TF-IDF matches directly |

### API Keys

#### Getting Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikeys)
2. Click "Create API Key"
3. Copy the key to `.env`

#### Getting Hugging Face Token

1. Sign up at [Hugging Face](https://huggingface.co)
2. Go to [Settings → Access Tokens](https://huggingface.co/settings/tokens)
3. Create a new token (with "read" permissions)
4. Copy to `.env`

---

## 🔄 How It Works

### Architecture Diagram

```
User Question
     ↓
[NLP Preprocessing]  ← NLTK: lowercase, tokenize, remove stopwords, lemmatize
     ↓
[TF-IDF Retrieval]   ← Cosine similarity against FAQ dataset (top-3)
     ↓
[Context Assembly]   ← Build prompt with context items + conversation history
     ↓
[LLM Generation]     ← Try Gemini → Try Hugging Face → Graceful fallback
     ↓
[Response Display]   ← Show in chat UI with typing indicator
```

### Step-by-Step Flow

1. **User Submits Question**  
   - Frontend sends message via `/chat` endpoint
   - Input validated (non-empty, max 500 chars)

2. **NLP Preprocessing**  
   - `preprocess.py` applies:
     - Lowercase normalization
     - Regex-based alphanumeric filtering
     - NLTK word tokenization
     - Stopword removal (English)
     - WordNet lemmatization
   - Result: cleaned token stream for matching

3. **TF-IDF Retrieval**  
   - `retriever.py` maintains an in-memory TF-IDF matrix
   - Computes cosine similarity between user question and all FAQ questions
   - Returns top-3 most relevant Q/A pairs with scores
   - If no results: returns first 3 FAQs (fallback)

4. **Prompt Construction**  
   - `llm_service.py` builds multi-section prompt:
     ```
     === Knowledge Base Context ===
     [1] Q: ... A: ...
     [2] Q: ... A: ...
     [3] Q: ... A: ...
     
     === Recent Conversation ===
     User: ... Bot: ...
     User: ... Bot: ...
     
     === Customer Question ===
     <actual user question>
     
     Please provide a concise and helpful answer:
     ```

5. **LLM Integration with Fallback**
   - **Try Gemini**: Call `google.genai` API
     - System instruction: "You are a helpful customer support assistant..."
     - Max tokens: 512, Temperature: 0.4
     - Timeout: 30 seconds
   - **If Gemini fails**: Try Hugging Face InferenceClient
   - **If both fail**: Return best TF-IDF match with disclaimer
   - **If no context**: Polite apology message

6. **Response Storage & Display**
   - Bot answer appended to session history (last 5 turns)
   - Frontend displays in real-time with smooth animations
   - Chat history persists until page refresh or clear button

---

## 🧠 NLP Components Deep Dive

### Preprocessing Pipeline (`nlp/preprocess.py`)

```python
preprocess("How can I RETURN my order?", return_tokens=True)
# → ['return', 'order']

preprocess("How can I RETURN my order?", return_tokens=False)
# → "return order"
```

**Process:**
1. **Lowercase**: `"HOW"` → `"how"`
2. **Alphanumeric Filter**: Remove special chars, keep spaces
3. **Tokenization**: Split into words via NLTK
4. **Stopword Removal**: Filter common words (the, is, and, ...)
5. **Lemmatization**: Convert to base form (returns→return, running→run)

**Auto-downloads**: NLTK requires corpora (punkt, stopwords, wordnet, omw-1.4) on first run.

### TF-IDF Retrieval (`nlp/retriever.py`)

```python
get_top_k_answers("How do I track my order?", k=3)
# → [
#     {"question": "How do I track my order?", "answer": "...", "score": 0.98},
#     {"question": "Can I change my shipping address?", "answer": "...", "score": 0.45},
#     {"question": "Do you offer international shipping?", "answer": "...", "score": 0.38}
#   ]
```

**Features:**
- **Bi-grams**: `ngram_range=(1,2)` captures single words and word pairs
- **Min DF**: `min_df=1` includes rare terms (important for FAQs)
- **Cosine Similarity**: Measures vector angle (0.0 = dissimilar, 1.0 = identical)
- **Caching**: TF-IDF matrix built once on startup, reused for all queries

### Dataset Pipeline (`nlp/retriever.py`)

**Loading Priority:**

1. **Hugging Face Hub** – Downloads `MakTek/Customer_support_faqs_dataset`
   - Saves to `/data/dataset.json` for offline use
   - Success message: `[retriever] Dataset saved to data/dataset.json (500 rows)`

2. **Local Cache** – If Hub unavailable, loads from `/data/dataset.json`
   - Success message: `[retriever] Loaded 500 rows from cache`

3. **Built-in Fallback** – 10 hardcoded Q/A pairs (always available)
   - Success message: `[retriever] Using built-in fallback Q/A sample`

**Data Format:**
```json
[
  {
    "question": "What is your return policy?",
    "answer": "You can return any item within 30 days..."
  },
  ...
]
```

---

## 🤖 LLM Integration (`nlp/llm_service.py`)

### Gemini (Primary Provider)

```python
_call_gemini(prompt)
# ↓
# google.genai.Client.models.generate_content()
# - Model: gemini-2.0-flash
# - Max output: 512 tokens
# - Temperature: 0.4 (more deterministic)
# - System instruction: Custom support assistant persona
# ↓
# Returns: str (response text) or None (on error)
```

**Error Handling:**
- Catches `TimeoutError` (30s limit)
- Validates response is non-empty
- Prints detailed error logs for debugging
- Returns `None` to trigger fallback

### Hugging Face (Fallback Provider)

```python
_call_hf(prompt)
# ↓
# huggingface_hub.InferenceClient.text_generation()
# - Model: HuggingFaceH4/zephyr-7b-beta (7B open-source)
# - Max new tokens: 512
# - Temperature: 0.4
# - Stop sequences: ["==="]
# ↓
# Returns: str or None (on error)
```

**Why Fallback?**
- Open-source model (no rate limits)
- Works with HF token authentication
- Similar instruction-following capability
- Graceful for demo environments

### Graceful Degradation

If both LLMs fail:
1. Return best TF-IDF match with disclaimer
2. If no retrieval context: apologize and suggest contacting support

---

## 📊 Demo Questions for Classroom

**Test these to demonstrate full RAG pipeline:**

1. **"What is your return policy?"**  
   - Expected: Should retrieve FAQ about returns, generate natural response

2. **"How do I track my order?"**  
   - Expected: Direct match with tracking FAQ

3. **"Can I change my address after ordering?"**  
   - Expected: Should find address change FAQ, contextualize in response

4. **"Do you ship internationally?"**  
   - Expected: Match shipping FAQ, handle variations

5. **"What payment methods do you accept?"**  
   - Expected: Retrieve payment FAQ, list options naturally

6. **"My order arrived damaged, what should I do?"**  
   - Expected: Match damaged item FAQ, provide clear steps

7. **"How do I reset my password?"**  
   - Expected: Account/password FAQ, provide reset link instructions

8. **"Is my data secure?"**  
   - Expected: Security FAQ, explain encryption/privacy

9. **"Can I cancel my order?"**  
   - Expected: Cancellation policy, mention 24-hour window

10. **"I forgot my email, can I still log in?"**  
    - Expected: Should handle variations, graceful fallback if not in FAQ

---

## ❓ Viva Questions & Answers

### **1. What is TF-IDF and why is it used here?**

**Answer:**  
TF-IDF (Term Frequency-Inverse Document Frequency) assigns importance scores to words:
- **TF**: How often a word appears in a document
- **IDF**: How unique the word is across all documents
- **Why**: Captures semantic relevance without training. Common words (the, is) get low weights, specific terms (return, tracking) get high weights. Cosine similarity then measures question-FAQ similarity efficiently.

---

### **2. Why use LLM with retrieval instead of just LLM?**

**Answer:**  
- **Just LLM**: Might hallucinate or use outdated knowledge; high token cost
- **RAG (Retrieval-Augmented Generation)**: Grounds response in actual FAQ data, ensures factual consistency, reduces hallucination, cheaper (smaller prompts), controllable knowledge cutoff
- This project implements RAG: retrieve context first, then ask LLM to generate using that context

---

### **3. How does preprocessing help?**

**Answer:**  
Preprocessing normalizes text for matching:
- "returning", "returns", "returned" → "return" (lemmatization finds same root)
- "HELLO hello HeLLo" → all same (lowercase)
- Removes noise (stopwords like "the", "and")
- Result: Better semantic matching between variations of customer questions and FAQ

---

### **4. What happens if Gemini API fails?**

**Answer:**  
Automatic fallback chain:
1. Try Gemini → on failure or timeout
2. Try Hugging Face InferenceClient → on failure
3. Use best TF-IDF match with disclaimer → always succeeds
4. If no FAQ context, apologize politely

User never sees a crash; they always get an answer.

---

### **5. What is session history, and why trim to 5 turns?**

**Answer:**  
Session history = conversation context stored in browser cookies.  
**Why trim to 5?**
- Cookies have size limit (~4KB)
- Prevents cookie overflow errors
- 5 turns (≈1KB) safely within limits
- Recent context is most relevant anyway
- Older messages aren't needed for response generation

---

### **6. Explain the system instruction for Gemini.**

**Answer:**  
System instruction is like a "persona" or "role" prompt:
```
"You are a helpful and friendly customer support assistant. 
Answer using the provided knowledge base context. 
If context insufficient, give best possible answer and ask for clarification. 
Keep replies concise."
```
This guides Gemini to:
- Stay in-character as support assistant
- Use provided context (reduces hallucination)
- Ask clarifying questions if needed
- Be brief (better UX)

---

### **7. Why n-grams (1,2) in TF-IDF?**

**Answer:**  
- **Unigrams (1)**: Single words ("return", "policy")
- **Bigrams (2)**: Word pairs ("return policy", "track order")
- **Why both?**: Captures both specific terms AND common phrases
- Example: "return policy" as a unit matches better than separate words
- Trade-off: More features, slightly slower, but better accuracy

---

### **8. What is cosine similarity?**

**Answer:**  
Cosine similarity measures angle between vectors in word-embedding space:
- **0.0**: Orthogonal (completely different)
- **1.0**: Parallel (identical)
- **Why cosine?**: Fast to compute, magnitude-invariant (length doesn't matter)
- Example: "return" and "return policy" are different magnitudes but similar direction → high similarity

---

### **9. How does local caching work?**

**Answer:**  
Dataset loading priority:
1. **First run**: Download from Hugging Face, save to `/data/dataset.json`
2. **Subsequent runs**: Load from local `/data/dataset.json` (instant, no internet needed)
3. **If HF + cache unavailable**: Use 10 built-in Q/A pairs (always online)
4. **Benefit**: After first run, app works offline; faster startup

---

### **10. What's the architecture pattern demonstrated here?**

**Answer:**  
**Retrieval-Augmented Generation (RAG)**:
```
Question → Retrieval (what to retrieve)
        → Context (specific FAQ excerpts)
        → Generation (use context to generate answer)
        → Response (grounded, factual, controlled)
```
This is the industry standard for:
- Customer support chatbots
- Document Q&A
- Knowledge base assistants
- Production LLM systems (OpenAI plugins, LangChain, etc.)

---

## 🧪 Testing Checklist

Run these tests to verify everything works:

### **1. Startup Test**
```bash
python app.py
# Should print startup diagnostics without errors
# ✓ NLP modules loaded
# 🚀 Starting server...
```

### **2. API Health Check**
```bash
curl http://localhost:5000/health
# {"status":"ok","message":"...","version":"1.0.0"}
```

### **3. Offline Test (no internet)**
1. Disconnect internet
2. Start app (should use local cache or fallback)
3. Send test message → should get FAQ-based response

### **4. API Timeout Test**
1. Valid message → should respond in <30s
2. Check logs for "Gemini" or "Hugging Face" attempts
3. If API slow → should fall back gracefully

### **5. Empty Input Test**
- Send empty message → should show "Please type a message first."

### **6. Long Message Test**
- Send >500 chars → should reject

### **7. Session History Test**
- Send 6+ messages → only last 5 stored
- Check browser DevTools → Cookies → look for session size

### **8. Preprocessing Test**
```python
from nlp.preprocess import preprocess
preprocess("What's your RETURN policy?")
# Should output: "return policy"
```

### **9. Retrieval Test**
```python
from nlp.retriever import get_top_k_answers
get_top_k_answers("track order")
# Should return 3 items with scores
```

### **10. Frontend Test**
- Open http://localhost:5000
- Type message
- Should show typing indicator
- Response should appear with smooth animation
- Error toast should appear if network fails

---

## 🚢 Deployment Notes

### Production Deployment

**Environment Variables (Required):**
```bash
GEMINI_API_KEY=<your_key>
HF_TOKEN=<optional_fallback>
FLASK_SECRET_KEY=<strong_random_string>
FLASK_DEBUG=false
PORT=5000
```

**Startup Commands:**
```bash
# Development (auto-reload)
FLASK_DEBUG=true python app.py

# Production (with Gunicorn)
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Production (Heroku)
git push heroku main
```

**Monitoring:**
- Check logs for `[llm]` messages indicating API usage
- Monitor response times (should be <3s for Gemini)
- Track fallback frequency (high fallback = API issues)

---

## 🐛 Troubleshooting

| Issue | Cause | Fix |
|-------|-------|-----|
| `GEMINI_API_KEY not found` | No .env file | Copy .env.example to .env, add real key |
| `ModuleNotFoundError: nltk` | Dependencies not installed | Run `pip install -r requirements.txt` |
| `Connection error` | No internet / API unreachable | App falls back to TF-IDF matches |
| `Slow responses` | API timeout | Increase `REQUEST_TIMEOUT` in llm_service.py |
| `[retriever] Hub download failed` | Network issue | Will use local cache or built-in fallback |
| `Error 500 on /chat` | Unhandled exception | Check terminal logs, open issue |
| `Chat is slow` | TF-IDF building on startup | Normal on first run; cached after that |

---

## 📚 Useful Links

- [Google Gemini API](https://aistudio.google.com)
- [Hugging Face Datasets](https://huggingface.co/datasets)
- [scikit-learn TF-IDF](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html)
- [NLTK Documentation](https://www.nltk.org)
- [Flask Documentation](https://flask.palletsprojects.com)
- [RAG Pattern](https://en.wikipedia.org/wiki/Retrieval-augmented_generation)

---

## 📝 License

This project is for educational purposes.

---

## 🎓 For Classroom Presenters

**Suggested Demo Flow (10 minutes):**

1. **Show Architecture** (2 min)  
   - Display diagram from README
   - Explain RAG pattern

2. **Start Server** (1 min)  
   - Run `python app.py`, show startup diagnostics

3. **Try Demo Questions** (5 min)  
   - Ask 3-4 questions from the list above
   - Point out retrieval happening (check logs for `[retriever]`)
   - Show LLM fallback if API slow

4. **Show Code** (2 min)  
   - Highlight preprocessing, retrieval, LLM integration
   - Explain error handling and fallback mechanism

**Assessment Rubric:**

| Criterion | Excellent | Good | Needs Work |
|-----------|-----------|------|-----------|
| **Architecture** | Explains RAG clearly with diagrams | Describes main flow | Unclear explanation |
| **Code Quality** | Clean, documented, robust | Working with some issues | Breaks easily |
| **NLP** | Preprocessing + retrieval working | Partial NLP implementation | No NLP demonstrated |
| **Fallback** | All 3 tiers working (Gemini→HF→TF-IDF) | 2 tiers working | Only 1 tier |
| **UI/UX** | Polished, responsive, animations | Functional but basic | Broken layout |
| **Presentation** | Clear, confident, answers questions | Prepared but hesitant | Unprepared |

---

**Made with ❤️ for NLP Learning**

```
User Message
     │
     ▼
[NLTK Preprocessing]  ←──── preprocess.py
     │
     ▼
[TF-IDF Retrieval]    ←──── retriever.py  (top-3 FAQ matches)
     │
     ▼
[LLM Generation]      ←──── llm_service.py  (Gemini → HF → fallback)
     │
     ▼
[Bot Response]  +  session history stored in Flask session
```

1. **Preprocessing** – Lowercase, tokenize, remove stopwords, lemmatize (NLTK)
2. **Retrieval** – TF-IDF cosine similarity against the MakTek FAQ dataset
3. **Generation** – Gemini (or HF) generates a natural answer using the retrieved context + last 3 conversation turns

---

## 🔌 API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET`  | `/` | Chat UI |
| `GET`  | `/health` | Server liveness check (returns JSON `{"status":"ok"}`) |
| `POST` | `/chat` | Send `msg` as form data; returns JSON `{"answer": "..."}` |

---

## 💬 Sample Queries & Expected Answers

| Query | Expected Response |
|-------|------------------|
| `What is your return policy?` | Returns policy up to 30 days, unused, original packaging |
| `How do I track my order?` | Explains tracking number sent via email after shipment |
| `I want a refund` | Explains refund process and eligibility |
| `Hello!` | Friendly greeting and offer to help |
| `What payment methods do you accept?` | Lists accepted cards and digital wallets |

---

## 📝 Notes & Assumptions

- **First run** requires internet to download the Hugging Face FAQ dataset. Subsequent runs use the local `data/dataset.json` cache.
- If no API keys are set, the app runs in **offline retrieval mode** and returns the best TF-IDF match with a polite message.
- NLTK corpora (`punkt`, `stopwords`, `wordnet`) are downloaded automatically on first run.
- Session history is stored server-side in Flask's signed cookie session (last 5 turns retained).
- **Rate limits**: Gemini free tier allows ~60 requests/minute; Hugging Face Inference API varies by model.
- Default Gemini model is `gemini-2.0-flash` if `GEMINI_MODEL` is not set.
