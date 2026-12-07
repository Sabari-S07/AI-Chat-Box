# AI-Powered Healthcare Information Chatbot

A Flask web application with a responsive chat UI, keyword-based intent routing, a local hospital knowledge base, safety handling, and optional OpenAI LLM responses.

## 1. Requirements

- Python 3.10 or newer
- pip
- A modern browser
- Optional: an OpenAI API key for LLM-generated answers

## 2. Run locally (Windows)

Open Command Prompt or PowerShell in this project folder:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python app.py
```

Open `http://127.0.0.1:5000`.

If PowerShell blocks activation, use Command Prompt or run:
```powershell
.venv\Scripts\activate.bat
```

## 3. Run locally (macOS / Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

Then open `http://127.0.0.1:5000`.

## 4. Enable the LLM (optional)

1. Create an API key in your provider dashboard.
2. Open `.env` and set:
   `OPENAI_API_KEY=your_key_here`
3. Optionally set `OPENAI_MODEL` to a model available to your account.
4. Restart the Flask server.

The app uses the official Python SDK and the Responses API. Keep the key in `.env`; never put it in browser JavaScript, commit it to Git, or share it in screenshots. API usage may incur charges. Without a key, the app still works in demo knowledge-base mode.

## 5. Customize hospital data

Edit `data/hospital.json`. Replace all sample details with information approved by the hospital:
- department and service list
- doctor names and live schedules
- appointment portal URL and instructions
- OPD and visiting hours
- lab and diagnostic services
- pharmacy location and hours
- emergency phone number
- health packages and prices
- insurer/TPA list and billing procedures

Do not deploy with placeholder phone numbers or sample schedules. Doctor availability should be connected to a live, authorised scheduling system for production use.

## 6. Try these demo questions

- Which departments are available?
- How can I book an appointment?
- What are the hospital timings?
- What laboratory services are available?
- Is the pharmacy open?
- Tell me about health check-up packages.
- Does the hospital accept cashless insurance?
- What should I do in an emergency?

The last question triggers a safety response. Emergency contact configuration is only a placeholder and must be verified for the deployment location.

## 7. API endpoints

- `GET /` — chatbot web interface
- `GET /api/health` — server and LLM status
- `POST /api/chat` — JSON request: `{"message":"your question"}`

Example:
```bash
curl -X POST http://127.0.0.1:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Which departments are available?"}'
```

## 8. Project structure

```text
healthcare_chatbot/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── data/
│   └── hospital.json
├── templates/
│   └── index.html
├── static/
│   ├── app.js
│   └── style.css
└── tests/
    └── test_app.py
```

## 9. Safety, privacy and production notes

- This is an information assistant, not a medical device or diagnostic service.
- It does not diagnose, prescribe, recommend dosages or replace a clinician.
- Emergency questions are handled before any LLM call. For real deployments, validate local emergency numbers and connect verified hospital emergency contacts.
- Do not collect patient identifiers, medical records, passwords, payment details or other sensitive information in chat.
- This starter does not save chat history. If you add storage, implement consent, access control, retention limits, encryption and applicable privacy/legal review.
- Add authentication, HTTPS, CSRF protections where relevant, rate limiting, monitoring, secure secret management and security testing before public deployment.
- For production doctor availability, appointments, insurance and billing, integrate authenticated hospital systems rather than relying on static JSON.

## 10. Troubleshooting

- `ModuleNotFoundError`: activate the virtual environment and run `pip install -r requirements.txt`.
- LLM unavailable: verify the API key, model access, network connection and account billing; demo mode remains available.
- Port in use: set `PORT=5001` in `.env`, restart, and open `http://127.0.0.1:5001`.
