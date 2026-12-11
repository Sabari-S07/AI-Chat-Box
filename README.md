# CarePoint — Enhanced Healthcare Information Chatbot

CarePoint is a Flask-based hospital information chatbot with a responsive interface, optional Google Gemini responses, a local hospital knowledge base, English/Tamil response selection, browser voice input, emergency-first safety handling and basic request throttling.

## Features
- Hospital departments, doctors, appointment procedures, timings, laboratory services, pharmacy, health packages, insurance and billing.
- Google Gemini integration using the official `google-genai` SDK.
- Knowledge-base fallback when Gemini is not configured or unavailable.
- English and Tamil response mode; browser voice input where supported.
- Emergency keyword handling before any AI request.
- Guardrails against diagnosis, prescribing and personal medication dosage advice.
- Input validation, 1,000-character limit and lightweight per-process rate limiting.
- Chat history is not stored by this starter app.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```
Copy `.env.example` to `.env`, add your private `GEMINI_API_KEY`, then run `python app.py`. Open http://127.0.0.1:5000.

## Vercel deployment
1. In Vercel → Project → Settings → Environment Variables, add `GEMINI_API_KEY` and optionally `GEMINI_MODEL`.
2. Apply the variables to the desired environments and redeploy.
3. Test `/api/health` and send a test message in the chat.

Never paste API keys into Python, HTML, JavaScript, GitHub commits, screenshots or public messages. Keep `.env` out of Git.

## Hospital data — IMPORTANT
Edit `data/hospital.json` and replace every sample item with information approved by the actual hospital before public use. Doctor names, schedules, opening hours, pharmacy details and packages in this demo are not verified. The hospital emergency phone is intentionally not configured. Do not present sample data as real availability or prices.

## Tests
Run `python -m unittest discover -s tests -v`.

## API
- `GET /` — web interface
- `GET /api/health` — app and AI-provider status
- `POST /api/chat` — JSON body: `{"message":"Which departments are available?","language":"en"}`; use `"ta"` for Tamil.

## Safety and privacy
CarePoint is an information assistant, not a medical device, clinician or emergency service. It must not diagnose, prescribe or provide personal treatment instructions. Emergency keyword detection is imperfect; anyone facing a possible emergency should contact local emergency services or seek immediate in-person help, not wait for this chatbot. Do not enter patient identifiers, medical records, passwords or payment details. The demo does not persist chat messages. The in-memory rate limiter is per process and is not a substitute for a shared production service. Before real-world use, obtain hospital approval, verify all data, add HTTPS, monitoring, robust abuse controls, privacy/legal review and authorised hospital-system integrations.
