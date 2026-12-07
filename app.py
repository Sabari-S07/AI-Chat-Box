
import json
import os
import re
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024

# Load hospital information
with open(BASE_DIR / "data" / "hospital.json", encoding="utf-8") as f:
    HOSPITAL = json.load(f)


# ----------------------------------
# GEMINI API CONFIGURATION
# ----------------------------------

client = None

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if GEMINI_API_KEY:
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        print("Gemini API connected successfully!")
    except Exception as e:
        print("Gemini initialization failed:", str(e))
        client = None
else:
    print("Gemini API key not found. Using demo mode.")

MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


# ----------------------------------
# EMERGENCY KEYWORDS
# ----------------------------------

EMERGENCY_TERMS = [
    "emergency",
    "urgent",
    "can't breathe",
    "cannot breathe",
    "chest pain",
    "unconscious",
    "severe bleeding",
    "stroke",
    "overdose",
    "suicidal"
]


# ----------------------------------
# MEDICAL SAFETY KEYWORDS
# ----------------------------------

MEDICAL_ADVICE_TERMS = [
    "diagnose",
    "diagnosis",
    "what disease",
    "which medicine",
    "prescribe",
    "dosage",
    "dose",
    "should i take",
    "treatment for",
    "symptoms of"
]


# ----------------------------------
# NLP INTENT KEYWORDS
# ----------------------------------

INTENT_KEYWORDS = {

    "departments": [
        "department", "speciality", "specialty",
        "cardiology", "neurology", "orthopedic",
        "orthopaedic", "pediatric", "paediatric",
        "dermatology", "medicine department"
    ],

    "doctors": [
        "doctor", "doctors", "specialist",
        "availability", "available doctor",
        "who is available", "consultant"
    ],

    "appointments": [
        "appointment", "book", "booking",
        "cancel", "reschedule", "schedule"
    ],

    "timings": [
        "timing", "timings", "opening",
        "open", "closing", "hours",
        "working hours", "visiting hours", "opd"
    ],

    "laboratory": [
        "lab", "laboratory", "diagnostic",
        "scan", "x-ray", "xray", "mri",
        "ct scan", "blood test", "test"
    ],

    "pharmacy": [
        "pharmacy", "medicine counter",
        "drug store", "chemist"
    ],

    "packages": [
        "health package", "checkup",
        "check-up", "full body",
        "screening package"
    ],

    "insurance": [
        "insurance", "cashless", "claim",
        "billing", "bill", "payment",
        "cost", "fees"
    ],

    "faqs": [
        "hello", "hi", "hey",
        "thank", "thanks", "help",
        "what can you do"
    ]
}


# ----------------------------------
# TEXT NORMALIZATION
# ----------------------------------

def normalize(text):

    return re.sub(
        r"\s+",
        " ",
        text.lower()
    ).strip()


# ----------------------------------
# INTENT DETECTION
# ----------------------------------

def detect_intent(message):

    text = normalize(message)

    for intent, terms in INTENT_KEYWORDS.items():

        if any(term in text for term in terms):
            return intent

    return "general"


# ----------------------------------
# HOSPITAL KNOWLEDGE BASE
# ----------------------------------

def knowledge_for(intent):

    if intent == "general":
        return HOSPITAL

    return {
        intent: HOSPITAL.get(intent, [])
    }


# ----------------------------------
# RULE-BASED SAFETY RESPONSES
# ----------------------------------

def rule_response(message):

    text = normalize(message)

    # Emergency handling
    if any(term in text for term in EMERGENCY_TERMS):

        number = HOSPITAL.get(
            "emergency", {}
        ).get(
            "local_emergency_number",
            "your local emergency number"
        )

        hospital_number = HOSPITAL.get(
            "emergency", {}
        ).get(
            "hospital_emergency_phone",
            "not configured"
        )

        return (
            "This may need urgent, in-person help. "
            "Please contact emergency services immediately "
            f"({number}). Do not wait for a chatbot reply. "
            f"Hospital emergency contact: {hospital_number}. "
            "Please verify the hospital contact before relying on it."
        )

    # Medical advice restrictions
    if any(term in text for term in MEDICAL_ADVICE_TERMS):

        return (
            "I can provide general healthcare information, "
            "but I cannot diagnose a condition, recommend "
            "medicines, or provide personal dosages. "
            "Please consult a qualified healthcare professional. "
            "If symptoms are severe or urgent, seek emergency care."
        )

    intent = detect_intent(message)

    if intent == "faqs":

        if any(x in text for x in ["hi", "hello", "hey"]):

            return (
                "Hello! Welcome to the Healthcare Information "
                "Assistant. I can help you with hospital departments, "
                "doctors, appointments, timings, laboratory services, "
                "pharmacy, health packages, insurance and billing."
            )

        return (
            "I can help with hospital departments, doctor schedules, "
            "appointments, timings, laboratory tests, pharmacy, "
            "health packages, insurance and billing. "
            "What would you like to know?"
        )

    return None


# ----------------------------------
# GEMINI AI RESPONSE GENERATION
# ----------------------------------

def llm_response(message, intent):

    if not client:
        return None

    context = json.dumps(
        knowledge_for(intent),
        ensure_ascii=False,
        indent=2
    )

    system_prompt = """
    You are an AI-powered Healthcare Information Assistant.

    Your responsibilities:

    1. Answer questions about hospital departments.
    2. Explain doctor availability using supplied data.
    3. Explain appointment procedures.
    4. Provide hospital timings.
    5. Explain laboratory and diagnostic services.
    6. Provide pharmacy information.
    7. Explain health check-up packages.
    8. Explain insurance and billing procedures.
    9. Answer general healthcare FAQs.

    IMPORTANT SAFETY RULES:

    - Use only the supplied hospital information for
      hospital-specific facts.
    - Never invent doctor schedules, prices, phone numbers,
      services, opening hours or insurance details.
    - If information is missing, say it is not available.
    - Do not diagnose diseases.
    - Do not prescribe medicines.
    - Do not recommend personal medicine dosages.
    - Do not replace professional medical advice.
    - For emergencies, direct users to emergency services.
    - Do not request sensitive patient information.

    Keep responses simple, professional and helpful.
    """

    try:

        prompt = f"""
        {system_prompt}

        HOSPITAL INFORMATION:

        {context}

        USER QUESTION:

        {message}

        Provide a clear and helpful response.
        """

        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )

        answer = response.text

        if answer:
            return answer.strip()

        return None

    except Exception:

        app.logger.exception("Gemini API request failed")

        return None


# ----------------------------------
# FORMAT KNOWLEDGE BASE RESPONSE
# ----------------------------------

def format_fallback(intent, info):

    labels = {

        "departments": "Hospital Departments and Services",
        "doctors": "Doctor Information and Availability",
        "appointments": "Appointment Procedure",
        "timings": "Hospital Timings",
        "laboratory": "Laboratory and Diagnostic Services",
        "pharmacy": "Pharmacy Information",
        "packages": "Health Check-up Packages",
        "insurance": "Insurance and Billing Information"
    }

    title = labels.get(
        intent,
        "Hospital Information"
    )

    if isinstance(info, list):

        details = "\n".join(
            f"• {item}" if isinstance(item, str)
            else f"• {item.get('name', item)}"
            for item in info
        )

    elif isinstance(info, dict):

        details = "\n".join(
            f"• {key.replace('_', ' ').title()}: {value}"
            for key, value in info.items()
        )

    else:

        details = str(info)

    return (
        f"{title}:\n"
        f"{details}\n\n"
        "Please confirm current details with hospital reception."
    )


# ----------------------------------
# HOME PAGE
# ----------------------------------

@app.get("/")
def index():

    return render_template(
        "index.html",
        hospital_name=HOSPITAL.get(
            "hospital_name",
            "Healthcare Assistant"
        )
    )


# ----------------------------------
# HEALTH CHECK API
# ----------------------------------

@app.get("/api/health")
def health():

    return jsonify({

        "status": "ok",

        "llm_enabled": bool(client),

        "ai_provider": "Google Gemini" if client else "Knowledge Base",

        "model": MODEL if client else None

    })


# ----------------------------------
# CHATBOT API
# ----------------------------------

@app.post("/api/chat")
def chat():

    payload = request.get_json(silent=True) or {}

    message = str(
        payload.get("message", "")
    ).strip()

    # Empty message validation
    if not message:

        return jsonify({

            "reply": "Please type a question so I can help."

        }), 400

    # Message length validation
    if len(message) > 1000:

        return jsonify({

            "reply": "Please keep your message under 1,000 characters."

        }), 413

    # Check safety rules first
    safe_reply = rule_response(message)

    if safe_reply:

        return jsonify({

            "reply": safe_reply,

            "mode": "safety"

        })

    # Detect user intent
    intent = detect_intent(message)

    # Generate Gemini response
    answer = llm_response(
        message,
        intent
    )

    if answer:

        return jsonify({

            "reply": answer,

            "mode": "gemini",

            "intent": intent

        })

    # Knowledge base fallback
    info = HOSPITAL.get(intent)

    if info:

        return jsonify({

            "reply": format_fallback(
                intent,
                info
            ),

            "mode": "knowledge-base",

            "intent": intent

        })

    # General fallback response
    return jsonify({

        "reply": (
            "I couldn't find that information in the "
            "currently configured hospital database. "
            "Please contact hospital reception for confirmation. "
            "You can ask about departments, doctors, appointments, "
            "timings, laboratory services, pharmacy, health packages, "
            "insurance or billing."
        ),

        "mode": "fallback",

        "intent": intent

    })


# ----------------------------------
# RUN FLASK APPLICATION
# ----------------------------------

if __name__ == "__main__":

    app.run(

        host="127.0.0.1",

        port=int(
            os.getenv("PORT", "5000")
        ),

        debug=False

    )
