# 🚀 Quick Start Guide

## System Requirements

- **OS**: Windows, macOS, or Linux
- **Python**: 3.10+ (check: `python --version`)
- **RAM**: 2GB minimum (4GB recommended)
- **Internet**: Required for first run (downloads dataset and NLTK data)

---

## Installation (5 minutes)

### Step 1: Navigate to Project

```bash
cd NLP_lab-project
```

### Step 2: Create Virtual Environment

**Windows:**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs all required packages:
- Flask, scikit-learn, NLTK, pandas, datasets
- google-genai, huggingface-hub, python-dotenv

### Step 4: Configure Environment

**Windows:**
```bash
copy .env.example .env
```

**macOS / Linux:**
```bash
cp .env.example .env
```

Then edit `.env`:
```env
GEMINI_API_KEY=your_key_here
HF_TOKEN=optional_fallback_token
LLM_PROVIDER=gemini
FLASK_SECRET_KEY=any_random_string
```

**Getting API Keys:**
- **Gemini**: [https://aistudio.google.com/app/apikeys](https://aistudio.google.com/app/apikeys)
- **HF Token**: [https://huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)

### Step 5: Verify Setup (Optional)

```bash
python verify_setup.py
```

Should show:
```
✓ Python 3.10+ – OK
✓ Flask – OK
✓ scikit-learn – OK
... (all green)
✓ Setup looks good!
```

---

## Running the Application

### Start the Server

```bash
python app.py
```

**Expected Output:**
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

### Open in Browser

Visit: **http://127.0.0.1:5000**

---

## First Run Notes

⏱️ **First startup takes 30-60 seconds** (downloading NLTK data + dataset)

**What happens:**
1. NLTK downloads required corpora (punkt, stopwords, wordnet, omw-1.4)
2. Hugging Face downloads FAQ dataset (~2MB)
3. Dataset saved locally to `/data/dataset.json`
4. TF-IDF index built and cached in memory
5. Ready for requests

**Subsequent runs:**
- 5-10 seconds startup (uses cached data)
- Works offline if internet unavailable

---

## Testing the Chatbot

### Via Web UI

1. Open http://127.0.0.1:5000
2. Type a question: **"What is your return policy?"**
3. Should get instant response

### Via Terminal (curl)

```bash
curl -X POST http://localhost:5000/chat \
  -d "msg=How do I track my order?"
```

Response:
```json
{"answer": "Once your order ships, you will receive a tracking number..."}
```

### Health Check

```bash
curl http://localhost:5000/health
```

Response:
```json
{"status":"ok","message":"Customer Support Chatbot is running.","version":"1.0.0"}
```

---

## Demo Questions to Try

1. "What is your return policy?"
2. "How do I track my order?"
3. "Can I change my shipping address?"
4. "Do you offer international shipping?"
5. "What payment methods do you accept?"

---

## Stopping the Server

Press **Ctrl+C** in the terminal

---

## Troubleshooting

### "GEMINI_API_KEY not found"
- Make sure `.env` file exists in the project root
- Copy from `.env.example` if missing
- Reload terminal after creating `.env`

### "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### "Address already in use (Port 5000)"
Change port in code:
```python
app.run(port=5001)  # Use different port
```

Or kill existing process:
```bash
lsof -i :5000  # Find process
kill -9 <PID>  # Kill it
```

### Slow startup (taking >2 min)
- First run always slow (NLTK + dataset download)
- Check internet speed
- Subsequent runs will be faster (~5-10s)

### "Connection refused" to LLM API
- Check internet connectivity
- App automatically falls back to TF-IDF matches
- Check logs for `[llm]` messages

---

## Advanced Usage

### Disable Gemini, Use HF Only

In `.env`:
```env
LLM_PROVIDER=hf
```

### Run in Debug Mode

In `.env`:
```env
FLASK_DEBUG=true
```

Or:
```bash
FLASK_DEBUG=true python app.py
```

### Change Port

In `.env`:
```env
PORT=8000
```

Or:
```bash
PORT=8000 python app.py
```

### Use Hugging Face Model Instead

In `.env`:
```env
HF_MODEL=mistralai/Mistral-7B-Instruct-v0.2
```

---

## Next Steps

- Read [README.md](README.md) for full documentation
- Check [nlp/](nlp/) for component details
- Explore [static/style.css](static/style.css) for UI customization
- Review viva questions in README for presentation prep

---

## Support

For issues:
1. Check the Troubleshooting section above
2. Review logs in terminal for `[error]` messages
3. Check if `.env` is properly configured
4. Verify internet connectivity
5. Try fresh install: `pip install --force-reinstall -r requirements.txt`

**Happy Chatting! 🚀**
