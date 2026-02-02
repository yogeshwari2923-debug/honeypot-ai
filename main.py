from fastapi import FastAPI, Header, HTTPException
import re
from typing import Dict, List

app = FastAPI(
    title="Agentic Honeypot for Scam Detection",
    description="Autonomous AI honeypot that detects scams and extracts intelligence",
    version="1.0"
)

# 🔐 API KEY (use same key in Honeypot Tester)
API_KEY = "my-secret-key"


# -------------------------------------------------
# Scam Detection Logic
# -------------------------------------------------
def detect_scam(message: str):
    keywords = [
        "lottery", "won", "urgent", "otp",
        "verify", "click", "free", "prize",
        "bank", "account", "limited time",
        "upi", "payment", "transfer"
    ]

    score = 0
    for word in keywords:
        if word in message.lower():
            score += 1

    confidence = min(score / len(keywords), 1.0)
    is_scam = score >= 3
    return is_scam, round(confidence, 2)


# -------------------------------------------------
# Honeypot Persona Logic
# -------------------------------------------------
def persona_reply(message: str):
    replies = [
        "Oh really? I didn’t apply for anything 🤔 Can you explain?",
        "I’m not very technical. Is this from my bank?",
        "Okay… what do I need to do next?",
        "Is this urgent? I’m a bit confused.",
        "Can you send me the details again?"
    ]

    return replies[hash(message) % len(replies)]


# -------------------------------------------------
# Scam Intelligence Extraction
# -------------------------------------------------
def extract_data(text: str) -> Dict[str, List[str]]:
    bank_accounts = re.findall(r"\b\d{9,18}\b", text)
    upi_ids = re.findall(r"[a-zA-Z0-9.\-_]{2,}@[a-zA-Z]{2,}", text)
    phishing_links = re.findall(r"https?://[^\s]+", text)

    return {
        "bank_accounts": list(set(bank_accounts)),
        "upi_ids": list(set(upi_ids)),
        "phishing_links": list(set(phishing_links))
    }


# -------------------------------------------------
# Honeypot API Endpoint
# -------------------------------------------------
@app.post("/honeypot/chat")
def honeypot_chat(
    data: Dict,
    x_api_key: str = Header(None)
):
    # 🔐 API Authentication
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized: Invalid API Key")

    message = data.get("message", "")

    if not message:
        raise HTTPException(status_code=400, detail="Message is required")

    # 🕵️ Detect scam
    is_scam, confidence = detect_scam(message)

    # 🧠 Extract intelligence
    extracted_data = extract_data(message)

    # 🤖 Persona response
    reply = persona_reply(message) if is_scam else "Thank you for reaching out."

    # 📦 Final structured response
    return {
        "scam_detected": is_scam,
        "confidence_score": confidence,
        "persona_used": "Innocent Cooperative User" if is_scam else "Normal User",
        "persona_reply": reply,
        "extracted_intelligence": extracted_data,
        "conversation_log": [
            {"role": "scammer", "message": message},
            {"role": "honeypot_ai", "message": reply}
        ]
    }


# -------------------------------------------------
# Health Check Endpoint (Optional but helpful)
# -------------------------------------------------
@app.get("/")
def health_check():
    return {
        "status": "Honeypot API is running",
        "message": "Ready for scam detection and intelligence extraction"
    }
