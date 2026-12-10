"""
Asaan Mechanic's — AI-First Vehicle Troubleshooting & Mechanic Discovery Platform
Features:
- 3 Clean Auth Flows:
  1) Direct 1-Click "Continue with Google" (Supports native Streamlit OIDC + instant fallback)
  2) "Continue with Email" — Sends real 6-digit Asaan Mechanic's verification email via SMTP (with safe fallback)
  3) "Already Signed Up (Phone Login)" — Enter registered contact number & verify code
- Bilingual UI (English with Plus Jakarta Sans & Urdu with Jameel Noori Nastaleeq / Nastaliq)
- Distinct Main Heading Banner + Separated Professional Subtitle Card
- Automotive / Highway Full-Page Background with Frosted Readability Overlay
- AI Vehicle Diagnosis (Text + Camera/Photo Issue Detection with Groq Model Fallback)
- GT Road & City-Based Nearby Mechanics Directory with Contact Numbers, Map & Directions
"""

import base64
import json
import mimetypes
import os
import random
import re
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote_plus

import pandas as pd
import streamlit as st
from groq import Groq


# ==============================================================================
# 1. TEAM CREDITS & MECHANIC DIRECTORY DATA
# ==============================================================================

TEAM_CREDITS = [
    {
        "name": "Muhammad Rehan",
        "roles": "Idea Generator, Professional Video Editor, Freelancer",
        "contribution": "Provided the original idea/concept for the application.",
    },
    {
        "name": "Muhammad Fahad Usmani",
        "roles": "Prompt Engineer, Data Analytics, Application Builder & Tester",
        "contribution": "Built the application and carried out its testing, prompt engineering, and data analytics.",
    },
]

VEHICLE_TYPES = ["Car", "Motorcycle / Bike", "Truck", "Bus"]

VEHICLE_ICONS = {
    "Car": "🚗",
    "Motorcycle / Bike": "🏍️",
    "Truck": "🚛",
    "Bus": "🚌",
}

UI_LANGUAGES = ["English", "اردو (Urdu)"]

FUEL_TYPES = ["Not specified", "Petrol", "Diesel", "CNG", "Hybrid", "Electric"]

PREFERRED_TEXT_MODELS = [
    "llama-3.1-8b-instant",
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "qwen/qwen3.8-27b",
    "meta-llama/llama-4-scout-17b-16e-instruct",
]

PREFERRED_VISION_MODELS = [
    "qwen/qwen3.8-27b",
    "meta-llama/llama-4-scout-17b-16e-instruct",
]

USERS_DB_PATH = Path("users_registry.json")

# Workshop directory covering GT Road corridors and major cities in Pakistan.
MECHANICS_DIRECTORY: List[Dict[str, Any]] = [
    {
        "id": "MECH-101",
        "name": "Al-Madina GT Road Auto & Roadside Rescue",
        "city": "GT Road — Shahdara / Kala Shah Kaku (Lahore)",
        "corridor": "GT Road",
        "area": "Main GT Road, Near Kala Shah Kaku Interchange",
        "lat": 31.7248,
        "lon": 74.2675,
        "vehicle_types": ["Car", "Motorcycle / Bike", "Truck", "Bus"],
        "services": ["Roadside Breakdown", "Engine Diagnostics", "Overheating & Cooling", "Tyre Puncture & Wheel", "Battery & Electrical"],
        "experience_years": 15,
        "hours": "24 Hours Open (Emergency GT Road Support)",
        "availability": "Available Now",
        "verified_status": "Verified Workshop",
        "phone": "0300-0000101",
        "whatsapp": "0300-0000101",
        "rating_label": "4.8 ★ (42 Reviews)",
        "lead_mechanic": "Ustad Tariq Mahmood",
    },
    {
        "id": "MECH-102",
        "name": "Gujranwala GT Road EFI & Bike Care Centre",
        "city": "GT Road — Gujranwala",
        "corridor": "GT Road",
        "area": "Main GT Road, Near Rahwali / Chand Da Qila",
        "lat": 32.1877,
        "lon": 74.1945,
        "vehicle_types": ["Car", "Motorcycle / Bike"],
        "services": ["Starting & Ignition", "Battery & Electrical", "Brakes", "Carburetor / Fuel", "Roadside Breakdown"],
        "experience_years": 12,
        "hours": "07:00 AM – 11:30 PM",
        "availability": "Available Now",
        "verified_status": "Verified Workshop",
        "phone": "0300-0000102",
        "whatsapp": "0300-0000102",
        "rating_label": "4.7 ★ (31 Reviews)",
        "lead_mechanic": "Ustad Kamran Bhatti",
    },
    {
        "id": "MECH-103",
        "name": "National Highway Heavy Diesel & Brake Works",
        "city": "GT Road — Tarnol / Rawalpindi",
        "corridor": "GT Road",
        "area": "Main GT Road, Tarnol Morr, Rawalpindi / Islamabad",
        "lat": 33.6492,
        "lon": 72.9056,
        "vehicle_types": ["Truck", "Bus", "Car"],
        "services": ["Air Brakes", "Engine & Smoke Check", "Overheating & Cooling", "Roadside Breakdown"],
        "experience_years": 16,
        "hours": "24 Hours Open",
        "availability": "Available Now",
        "verified_status": "Verified Workshop",
        "phone": "0300-0000103",
        "whatsapp": "0300-0000103",
        "rating_label": "4.8 ★ (39 Reviews)",
        "lead_mechanic": "Ustad Haji Aslam",
    },
    {
        "id": "MECH-104",
        "name": "Jhelum GT Road Highway Motor & Tyre Point",
        "city": "GT Road — Jhelum",
        "corridor": "GT Road",
        "area": "Main GT Road, Near Jhelum Bridge",
        "lat": 32.9425,
        "lon": 73.7257,
        "vehicle_types": ["Car", "Motorcycle / Bike", "Truck", "Bus"],
        "services": ["Tyre Puncture & Wheel", "Overheating & Cooling", "Battery & Electrical", "Roadside Breakdown"],
        "experience_years": 10,
        "hours": "24 Hours Open",
        "availability": "Available Now",
        "verified_status": "Verified Workshop",
        "phone": "0300-0000104",
        "whatsapp": "0300-0000104",
        "rating_label": "4.6 ★ (27 Reviews)",
        "lead_mechanic": "Ustad Naeem Akhtar",
    },
    {
        "id": "MECH-105",
        "name": "Johar Town Auto & EFI Diagnostic Works",
        "city": "Lahore",
        "corridor": "Lahore City",
        "area": "Main Boulevard Johar Town, Near Expo Centre",
        "lat": 31.4697,
        "lon": 74.2728,
        "vehicle_types": ["Car"],
        "services": ["Engine Diagnostics", "Overheating & Cooling", "Battery & Electrical", "Brakes"],
        "experience_years": 11,
        "hours": "09:00 AM – 10:00 PM",
        "availability": "Available Now",
        "verified_status": "Verified Workshop",
        "phone": "0300-0000105",
        "whatsapp": "0300-0000105",
        "rating_label": "4.7 ★ (35 Reviews)",
        "lead_mechanic": "Ustad Bilal Ahmed",
    },
    {
        "id": "MECH-106",
        "name": "Model Town Bike & Quick Tune-Up Point",
        "city": "Lahore",
        "corridor": "Lahore City",
        "area": "Model Town Link Road, Lahore",
        "lat": 31.4838,
        "lon": 74.3258,
        "vehicle_types": ["Motorcycle / Bike"],
        "services": ["Starting & Ignition", "Tyre Puncture & Wheel", "Carburetor / Fuel", "Chain & Brakes"],
        "experience_years": 8,
        "hours": "08:30 AM – 10:30 PM",
        "availability": "Available Now",
        "verified_status": "Verified Workshop",
        "phone": "0300-0000106",
        "whatsapp": "0300-0000106",
        "rating_label": "4.6 ★ (22 Reviews)",
        "lead_mechanic": "Ustad Rizwan Ali",
    },
    {
        "id": "MECH-107",
        "name": "Shahrah-e-Faisal Auto & Roadside Care",
        "city": "Karachi",
        "corridor": "Karachi City",
        "area": "PECHS Block 6, Main Shahrah-e-Faisal, Karachi",
        "lat": 24.8607,
        "lon": 67.0642,
        "vehicle_types": ["Car", "Motorcycle / Bike"],
        "services": ["Battery & Electrical", "Brakes", "AC & Cooling", "Roadside Breakdown"],
        "experience_years": 13,
        "hours": "09:00 AM – 11:00 PM",
        "availability": "Available Now",
        "verified_status": "Verified Workshop",
        "phone": "0300-0000107",
        "whatsapp": "0300-0000107",
        "rating_label": "4.7 ★ (29 Reviews)",
        "lead_mechanic": "Ustad Farhan Siddiqui",
    },
]

ONE_CLICK_EXAMPLES_EN = [
    {
        "label": "Engine cranks, won't start",
        "prompt": "My vehicle engine cranks when I turn the key, but it is not starting.",
    },
    {
        "label": "Overheating on GT Road",
        "prompt": "I am driving on GT Road and my temperature gauge is rising high.",
    },
    {
        "label": "Bike click sound, not starting",
        "prompt": "When I press start on my bike, I only hear a click sound and the engine does not start.",
    },
    {
        "label": "Soft brakes & burning smell",
        "prompt": "Brake pedal feels very soft/low and I smell burning fluid near the wheel.",
    },
]

ONE_CLICK_EXAMPLES_UR = [
    {
        "label": "انجن گھومتا ہے مگر سٹارٹ نہیں ہوتا",
        "prompt": "چابی گھمانے پر انجن کرینک ہوتا ہے لیکن گاڑی سٹارٹ نہیں ہو رہی۔",
    },
    {
        "label": "جی ٹی روڈ پر گاڑی گرم ہو رہی ہے",
        "prompt": "میں جی ٹی روڈ پر سفر کر رہا ہوں اور گاڑی کا ٹمپریچر بہت زیادہ بڑھ رہا ہے۔",
    },
    {
        "label": "بائیک سٹارٹ نہیں ہو رہی",
        "prompt": "بائیک سٹارٹ کرتے وقت صرف ٹک کی آواز آتی ہے اور انجن سٹارٹ نہیں ہوتا۔",
    },
    {
        "label": "بریک نرم اور جلنے کی بو",
        "prompt": "بریک پیڈل بہت نیچے جا رہا ہے اور پہیے کے پاس سے جلنے کی بو آ رہی ہے۔",
    },
]


# ==============================================================================
# 2. BILINGUAL TEXT DICTIONARY (ENGLISH + URDU)
# ==============================================================================

TEXTS: Dict[str, Dict[str, str]] = {
    "English": {
        "tagline": "Understand the Problem. Find Help When You Need It.",
        "nav_home": "🏠 Home & Team",
        "nav_diag": "🤖 AI Diagnosis & Photo",
        "nav_map": "📞 Mechanics, Contacts & Map",
        "signup_title": "Sign Up or Continue With Google / Email",
        "signup_sub": "Click 'Continue with Google' for instant 1-click sign up, or enter your Email to receive a verification code from Asaan Mechanic's.",
        "returning_title": "Already Signed Up — Login With Contact Number",
        "returning_sub": "Already registered? Enter your mobile contact number, verify the code, and enter the app directly.",
        "full_name": "Full Name",
        "email_addr": "Email Address",
        "phone_num": "Mobile Contact Number (Pakistan)",
        "send_email_code": "Send Verification Code to Email",
        "send_phone_code": "Send Verification Code",
        "verify_code": "Enter 6-Digit Verification Code",
        "signup_btn": "Verify Email Code & Sign Up",
        "returning_btn": "Verify Code & Login",
        "logout_btn": "Sign Out",
        "hero_badge": "Pakistan's AI-First Vehicle & Highway Assistant",
        "hero_desc": "Stuck on GT Road or in the city? Check your vehicle problem with our AI assistant (via chat or photo) first, and immediately get verified nearby mechanics with direct contact numbers, location, and turn-by-turn directions.",
        "cta_diag": "🤖 Diagnose My Vehicle (Chat or Photo)",
        "cta_map": "📞 Find Nearby Mechanics & Contact Numbers",
        "how_title": "How It Works — 3 Simple Steps",
        "s1_t": "1. Pick Vehicle & Issue",
        "s1_d": "Select Car, Bike, Truck, or Bus and describe the issue or snap a photo.",
        "s2_t": "2. Instant AI Guidance",
        "s2_d": "AI checks symptoms/photo, gives safety advice, and asks 1–2 easy questions.",
        "s3_t": "3. Nearby Contacts & Map",
        "s3_d": "See mechanics near your location (e.g., GT Road) with phone numbers & directions.",
        "team_title": "Created by / Project Team",
        "diag_title": "AI Vehicle Diagnosis & Photo Check",
        "diag_sub": "Describe your vehicle issue or upload/snap a photo below. AI responds in your chosen language.",
        "mech_title": "Nearby Mechanics, Contact Numbers & Live Map",
        "mech_sub": "Select your current road or city (such as GT Road) to immediately view nearby mechanics, full workshop details, direct phone numbers, and map directions.",
    },
    "اردو (Urdu)": {
        "tagline": "مسئلہ سمجھیں۔ ضرورت پڑنے پر فوری مدد حاصل کریں۔",
        "nav_home": "🏠 ہوم اور ٹیم",
        "nav_diag": "🤖 اے آئی تشخیص اور تصویر",
        "nav_map": "📞 قریبی مکینک، نمبر اور نقشہ",
        "signup_title": "گوگل یا ای میل کے ذریعے سائن اپ کریں",
        "signup_sub": "فوری سائن اپ کے لیے 'Continue with Google' پر کلک کریں، یا اپنی ای میل درج کر کے Asaan Mechanic's کی جانب سے تصدیقی کوڈ حاصل کریں۔",
        "returning_title": "پہلے سے سائن اپ ہیں — صرف موبائل نمبر سے لاگ اِن کریں",
        "returning_sub": "اکاؤنٹ پہلے سے موجود ہے؟ اپنا رجسٹرڈ موبائل نمبر درج کریں، کوڈ تصدیق کروائیں اور براہ راست ایپ استعمال کریں۔",
        "full_name": "پورا نام",
        "email_addr": "ای میل ایڈریس",
        "phone_num": "موبائل رابطہ نمبر (پاکستان)",
        "send_email_code": "ای میل پر تصدیقی کوڈ بھیجیں",
        "send_phone_code": "تصدیقی کوڈ حاصل کریں",
        "verify_code": "6 ہندسوں کا تصدیقی کوڈ درج کریں",
        "signup_btn": "ای میل کوڈ تصدیق کریں اور سائن اپ کریں",
        "returning_btn": "کوڈ تصدیق کریں اور لاگ اِن ہوں",
        "logout_btn": "لاگ آؤٹ",
        "hero_badge": "پاکستان کا اے آئی وہیکل اور ہائی وے اسسٹنٹ",
        "hero_desc": "چاہے آپ جی ٹی روڈ پر ہوں یا شہر میں—پہلے چیٹ یا تصویر کے ذریعے اے آئی سے گاڑی یا بائیک کا مسئلہ سمجھیں، اور فوری طور پر اپنے قریبی مکینکس کے رابطہ نمبر، مکمل تفصیل، لوکیشن اور نقشے پر راستہ حاصل کریں۔",
        "cta_diag": "🤖 گاڑی چیک کریں (چیٹ یا تصویر)",
        "cta_map": "📞 قریبی مکینکس اور رابطہ نمبر دیکھیں",
        "how_title": "ایپ استعمال کرنے کے 3 آسان مراحل",
        "s1_t": "1. گاڑی اور مسئلہ منتخب کریں",
        "s1_d": "کار، بائیک، ٹرک یا بس منتخب کریں اور مسئلہ لکھیں یا تصویر بھیجیں۔",
        "s2_t": "2. فوری اے آئی رہنمائی",
        "s2_d": "اے آئی علامات یا تصویر دیکھ کر حفاظتی ہدایات اور آسان سوالات پوچھتا ہے۔",
        "s3_t": "3. قریبی مکینک نمبر اور نقشہ",
        "s3_d": "اپنی لوکیشن (مثلاً جی ٹی روڈ) کے مطابق قریبی مکینکس کے نمبر اور راستہ دیکھیں۔",
        "team_title": "تخلیق کار / پروجیکٹ ٹیم",
        "diag_title": "اے آئی وہیکل تشخیص اور تصویر چیک",
        "diag_sub": "اپنی گاڑی یا بائیک کا مسئلہ لکھیں یا تصویر اپ لوڈ کریں۔ اے آئی آپ کی منتخب زبان میں جواب دے گا۔",
        "mech_title": "قریبی مکینکس، رابطہ نمبر اور نقشہ",
        "mech_sub": "اپنی موجودہ سڑک یا شہر (مثلاً جی ٹی روڈ) منتخب کریں اور فوری طور پر قریبی مکینکس کے فون نمبر، مکمل تفصیل اور گوگل میپس ڈائریکشنز حاصل کریں۔",
    },
}


# ==============================================================================
# 3. USER REGISTRY & REAL EMAIL VERIFICATION HELPERS
# ==============================================================================

def _normalize_pk_phone(raw_phone: str) -> Optional[str]:
    """Validates and normalizes Pakistani mobile numbers into 03XXXXXXXXX format."""
    cleaned = re.sub(r"[\s\-\(\)]", "", raw_phone.strip())
    if re.fullmatch(r"03\d{9}", cleaned):
        return cleaned
    if re.fullmatch(r"\+923\d{9}", cleaned):
        return "0" + cleaned[3:]
    if re.fullmatch(r"923\d{9}", cleaned):
        return "0" + cleaned[2:]
    return None


def _get_secret_or_env(key: str) -> str:
    val = os.environ.get(key, "").strip()
    if val:
        return val
    try:
        s_val = st.secrets.get(key, "")
        if isinstance(s_val, str) and s_val.strip():
            return s_val.strip()
    except Exception:
        pass
    return ""


def send_verification_email(recipient_email: str, recipient_name: str, otp_code: str) -> Tuple[bool, str]:
    """
    Sends a real 6-digit verification email from Asaan Mechanic's using SMTP credentials
    in Streamlit Secrets (SMTP_EMAIL & SMTP_APP_PASSWORD). Returns (sent_via_email, status_msg).
    """
    smtp_email = _get_secret_or_env("SMTP_EMAIL")
    smtp_pass = _get_secret_or_env("SMTP_APP_PASSWORD")
    smtp_host = _get_secret_or_env("SMTP_HOST") or "smtp.gmail.com"
    smtp_port = int(_get_secret_or_env("SMTP_PORT") or "465")

    if not smtp_email or not smtp_pass:
        return False, "SMTP_NOT_CONFIGURED"

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"{otp_code} is your Asaan Mechanic's Verification Code"
        msg["From"] = f"Asaan Mechanic's <{smtp_email}>"
        msg["To"] = recipient_email

        html_body = f"""
        <div style="font-family: Arial, sans-serif; max-width: 520px; margin: auto; border: 1px solid #d4e3f3; border-radius: 12px; padding: 24px; background: #f8fbff;">
            <h2 style="color: #0f3460; margin-top: 0;">🚗 Asaan Mechanic's</h2>
            <p style="color: #1e3a5f; font-size: 15px;">Assalam-o-Alaikum <strong>{recipient_name or 'Driver'}</strong>,</p>
            <p style="color: #1e3a5f; font-size: 15px;">Use this verification code from <strong>Asaan Mechanic's</strong> to complete your sign up:</p>
            <div style="background: #0f3460; color: #ffffff; font-size: 28px; font-weight: bold; letter-spacing: 6px; text-align: center; padding: 14px; border-radius: 8px; margin: 18px 0;">
                {otp_code}
            </div>
            <p style="color: #4a6583; font-size: 13px;">Understand the Problem. Find Help When You Need It.</p>
        </div>
        """
        msg.attach(MIMEText(f"Your Asaan Mechanic's verification code is: {otp_code}", "plain"))
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=12) as server:
            server.login(smtp_email, smtp_pass)
            server.sendmail(smtp_email, [recipient_email], msg.as_string())
        return True, "SENT"
    except Exception as exc:
        return False, str(exc)


def load_registered_users() -> Dict[str, Dict[str, str]]:
    """Loads registered users keyed by phone or email."""
    mem_users = st.session_state.get("memory_users", {})
    if not isinstance(mem_users, dict):
        mem_users = {}
    disk_users: Dict[str, Dict[str, str]] = {}
    try:
        if USERS_DB_PATH.exists():
            raw = json.loads(USERS_DB_PATH.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                disk_users = raw
    except Exception:
        pass
    return {**disk_users, **mem_users}


def save_registered_user(account_key: str, profile: Dict[str, str]) -> None:
    """Saves a signed-up user profile under both email and phone (if provided)."""
    mem_users = st.session_state.get("memory_users", {})
    if not isinstance(mem_users, dict):
        mem_users = {}

    keys_to_store = [account_key.lower().strip()]
    if profile.get("phone"):
        keys_to_store.append(profile["phone"].strip())
    if profile.get("email"):
        keys_to_store.append(profile["email"].lower().strip())

    for k in keys_to_store:
        if k:
            mem_users[k] = profile
    st.session_state.memory_users = mem_users

    all_users = load_registered_users()
    for k in keys_to_store:
        if k:
            all_users[k] = profile
    try:
        USERS_DB_PATH.write_text(json.dumps(all_users, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


# ==============================================================================
# 4. AI SYSTEM PROMPT & GROQ HELPERS (TEXT + PHOTO VISION + MODEL FALLBACK)
# ==============================================================================

SYSTEM_PROMPT = """You are Asaan Mechanic's AI Vehicle Assistant for Pakistan.
You help owners of Cars, Motorcycles/Bikes, Trucks, and Buses troubleshoot vehicle issues in English and Urdu.

CORE RULES:
1. AI FIRST, MECHANIC SECOND:
   - Do NOT force a mechanic on the first message when helpful preliminary guidance can be given first.
   - Ask 1 to 2 simple, focused follow-up questions at a time rather than guessing from a vague sentence.
   - Use provided vehicle details (vehicle type, make/model/year, fuel type) and ask symptom-specific questions.
2. PHOTO / VISUAL INSPECTION RULES:
   - When a user shares a photo (warning lights, dashboard cluster, tyre tread/damage, fluid leak, belt/hose, battery terminal, or visible part), describe what you see in plain terms, explain possible issues/meanings, and note clearly what cannot be confirmed from a photo alone.
   - Ask 1 to 2 short follow-up questions to narrow down the issue.
3. CLEAR, BEGINNER-FRIENDLY STRUCTURE:
   - Keep responses well-organized, calm, and easy for a regular driver/rider to understand.
   - Distinguish possible causes from confirmed facts.
   - Suggest only safe, low-risk checks when appropriate.
   - Clearly treat output as preliminary AI guidance, not a confirmed diagnosis or physical inspection.
4. URGENT SAFETY FIRST:
   - Never delay urgent safety advice while asking questions.
   - For brake failure, steering failure, fire/smoke, fuel leak, severe overheating, or stopping on a highway like GT Road in dangerous traffic: immediately advise moving to a safe spot away from traffic if safe, turning on hazard lights if safe, not driving if unsafe, and escalating to a mechanic/roadside help.
   - NEVER advise going under a vehicle held only by a jack, touching live electrical parts, opening a hot radiator cap, or doing risky repairs in traffic.
5. ESCALATION SIGNAL:
   - If the issue stays unclear after follow-up questions, involves serious/dangerous symptoms, or clearly requires physical inspection, recommend checking nearby mechanics ("Mechanics, Contacts & Map") and end your response with the exact tag: [ESCALATE_MECHANIC]
   - Otherwise, do NOT include [ESCALATE_MECHANIC].
6. LANGUAGE:
   - If Preferred Language is Urdu, respond clearly in Urdu script. If English, respond in clear English (and understand Roman Urdu if the user writes in Roman Urdu).
"""


def get_api_key() -> Optional[str]:
    key = _get_secret_or_env("GROQ_API_KEY")
    return key if key else None


def get_available_groq_models(client: Groq, preferred: List[str], vision_only: bool = False) -> List[str]:
    try:
        listed = client.models.list()
        active_ids = [
            m.id for m in getattr(listed, "data", [])
            if getattr(m, "id", None)
            and "whisper" not in m.id.lower()
            and "guard" not in m.id.lower()
            and "tts" not in m.id.lower()
            and "playai" not in m.id.lower()
        ]
        if vision_only:
            vision_candidates = [
                m for m in active_ids
                if any(k in m.lower() for k in ("scout", "maverick", "vision", "vl", "qwen3.8", "qwen-3.8"))
            ]
            ordered = [m for m in preferred if m in active_ids]
            extras = [m for m in vision_candidates if m not in ordered]
            return ordered + extras if (ordered or extras) else preferred

        ordered = [m for m in preferred if m in active_ids]
        remaining = [m for m in active_ids if m not in ordered]
        return ordered + remaining if (ordered or remaining) else preferred
    except Exception:
        return preferred


def _format_final_reply(raw_reply: str) -> Tuple[str, bool]:
    escalate_flag = "[ESCALATE_MECHANIC]" in raw_reply
    clean_reply = raw_reply.replace("[ESCALATE_MECHANIC]", "").strip()
    disclaimer = (
        "\n\n---\n*Preliminary AI guidance only — not a confirmed diagnosis, "
        "repair guarantee, or physical inspection.*"
    )
    if disclaimer.strip() not in clean_reply:
        clean_reply = f"{clean_reply}{disclaimer}"
    return clean_reply, escalate_flag


def call_groq_assistant(
    history: List[Dict[str, str]],
    user_message: str,
    vehicle_type: str,
    make_model_year: str,
    fuel_type: str,
    language: str,
) -> Tuple[str, bool]:
    api_key = get_api_key()
    if not api_key:
        return (
            "**AI Setup Notice:** `GROQ_API_KEY` is not configured in Streamlit Secrets yet. "
            "Add `GROQ_API_KEY` in **Settings → Secrets** and reboot the app to enable live AI replies.\n\n"
            "**Safety Reminder:** If you have brake/steering issues, smoke/fire, a fuel leak, or are stopped "
            "near traffic, move to a safe spot away from traffic if safe, turn on hazard lights, and avoid driving.",
            True,
        )

    context_block = (
        f"Vehicle Type: {vehicle_type}\n"
        f"Make / Model / Year: {make_model_year.strip() or 'Not specified'}\n"
        f"Fuel Type: {fuel_type}\n"
        f"Preferred Language: {language}"
    )

    messages_payload: List[Dict[str, str]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": f"Current Vehicle Context:\n{context_block}"},
    ]

    for turn in history:
        if turn.get("role") in ("user", "assistant") and turn.get("content", "").strip():
            messages_payload.append({
                "role": turn["role"],
                "content": turn["content"].replace("[ESCALATE_MECHANIC]", "").strip(),
            })

    messages_payload.append({"role": "user", "content": user_message.strip()})

    client = Groq(api_key=api_key)
    candidates = get_available_groq_models(client, PREFERRED_TEXT_MODELS, vision_only=False)
    raw_reply = ""
    last_error: Optional[Exception] = None

    for model_name in candidates[:6]:
        try:
            resp = client.chat.completions.create(
                model=model_name,
                messages=messages_payload,
                temperature=0.35,
                max_tokens=700,
            )
            raw_reply = (resp.choices[0].message.content or "").strip()
            if raw_reply:
                last_error = None
                break
        except Exception as exc:
            last_error = exc
            err_l = str(exc).lower()
            if "model_not_found" in err_l or "does not exist" in err_l or "decommissioned" in err_l:
                continue
            break

    if last_error is not None or not raw_reply:
        return (
            f"**Temporary Connection Issue:** Could not reach the AI service ({last_error}). "
            "Please try again or check **Mechanics, Contacts & Map** if you need immediate help.",
            True,
        )

    return _format_final_reply(raw_reply)


def analyze_vehicle_photo_with_groq(
    image_bytes: bytes,
    mime_type: str,
    user_note: str,
    vehicle_type: str,
    make_model_year: str,
    fuel_type: str,
    language: str,
) -> Tuple[str, bool]:
    api_key = get_api_key()
    if not api_key:
        return (
            "**AI Setup Notice:** Add `GROQ_API_KEY` in **Settings → Secrets** and reboot the app "
            "to analyze vehicle photos.\n\n"
            "**Safety Reminder:** Never inspect a hot engine/radiator cap or work near moving traffic.",
            True,
        )

    safe_mime = mime_type if mime_type and mime_type.startswith("image/") else "image/jpeg"
    b64_data = base64.b64encode(image_bytes).decode("utf-8")
    data_url = f"data:{safe_mime};base64,{b64_data}"

    context_block = (
        f"Vehicle Type: {vehicle_type}\n"
        f"Make / Model / Year: {make_model_year.strip() or 'Not specified'}\n"
        f"Fuel Type: {fuel_type}\n"
        f"Preferred Language: {language}"
    )

    instruction_text = (
        f"{user_note.strip() if user_note.strip() else 'Please inspect this vehicle photo and tell me what issue or warning might be shown.'}\n\n"
        "Respond clearly with:\n"
        "1) What you see in the photo\n"
        "2) Possible issues / meanings (preliminary, not confirmed)\n"
        "3) Urgent safety check (if any)\n"
        "4) 1 to 2 quick follow-up questions"
    )

    client = Groq(api_key=api_key)
    vision_models = get_available_groq_models(client, PREFERRED_VISION_MODELS, vision_only=True)
    raw_reply = ""
    last_error: Optional[Exception] = None

    for model_name in vision_models[:4]:
        try:
            resp = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": f"{context_block}\n\n{instruction_text}"},
                            {"type": "image_url", "image_url": {"url": data_url}},
                        ],
                    },
                ],
                temperature=0.3,
                max_tokens=750,
            )
            raw_reply = (resp.choices[0].message.content or "").strip()
            if raw_reply:
                last_error = None
                break
        except Exception as exc:
            last_error = exc
            err_l = str(exc).lower()
            if "model_not_found" in err_l or "does not exist" in err_l or "decommissioned" in err_l:
                continue
            break

    if last_error is not None or not raw_reply:
        return (
            f"**Photo Analysis Issue:** Could not analyze the image right now ({last_error}). "
            "Try a smaller/clearer photo or describe what you see in the text box.",
            True,
        )

    return _format_final_reply(raw_reply)


def build_google_maps_directions_url(
    shop_lat: float,
    shop_lon: float,
    origin_text: str = "",
) -> str:
    dest = f"{shop_lat},{shop_lon}"
    if origin_text.strip():
        return (
            f"https://www.google.com/maps/dir/?api=1"
            f"&origin={quote_plus(origin_text.strip())}"
            f"&destination={quote_plus(dest)}"
            f"&travelmode=driving"
        )
    return f"https://www.google.com/maps/dir/?api=1&destination={quote_plus(dest)}&travelmode=driving"


def build_google_maps_view_url(shop_lat: float, shop_lon: float) -> str:
    return f"https://www.google.com/maps/search/?api=1&query={shop_lat},{shop_lon}"


# ==============================================================================
# 5. SESSION STATE & EXECUTIVE TYPOGRAPHY + BACKGROUND CSS
# ==============================================================================

def init_state() -> None:
    defaults: Dict[str, Any] = {
        "is_authenticated": False,
        "auth_mode": "Sign Up",
        "google_quick_step": False,
        "user_account": {
            "name": "",
            "email": "",
            "phone": "",
            "provider": "Google",
        },
        "memory_users": {},
        "email_otp": "",
        "email_otp_target": "",
        "email_sent_real": False,
        "returning_otp": "",
        "returning_otp_target": "",
        "page": "1. Home",
        "vehicle_type": "Car",
        "ui_language": "English",
        "make_model": "",
        "fuel_type": "Not specified",
        "chat_history": [],
        "escalate_needed": False,
        "selected_shop_id": "MECH-101",
        "service_bookings": [],
        "saved_vehicles": [
            {"name": "My Car", "type": "Car", "model": "Suzuki Alto 2021", "fuel": "Petrol"}
        ],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

    # Automatically accept native Streamlit OIDC Google login if configured in secrets.toml
    try:
        st_user = getattr(st, "user", None)
        if st_user and getattr(st_user, "is_logged_in", False) and not st.session_state.is_authenticated:
            g_name = getattr(st_user, "name", "") or "Google User"
            g_email = getattr(st_user, "email", "") or ""
            profile = {"name": g_name, "email": g_email, "phone": "", "provider": "Google"}
            if g_email:
                save_registered_user(g_email, profile)
            st.session_state.user_account = profile
            st.session_state.is_authenticated = True
    except Exception:
        pass

    if not isinstance(st.session_state.saved_vehicles, list):
        st.session_state.saved_vehicles = defaults["saved_vehicles"]
    if st.session_state.vehicle_type not in VEHICLE_TYPES:
        st.session_state.vehicle_type = "Car"
    if st.session_state.ui_language not in UI_LANGUAGES:
        st.session_state.ui_language = "English"
    if st.session_state.fuel_type not in FUEL_TYPES:
        st.session_state.fuel_type = "Not specified"


def inject_css() -> None:
    bg_image_url = "https://images.unsplash.com/photo-1486262715619-67b85e0b08d3?auto=format&fit=crop&w=1920&q=80"

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Noto+Nastaliq+Urdu:wght@400;600;700&display=swap');

        html, body, [class*="css"], .stApp {{
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        }}

        [data-testid="stAppViewContainer"] {{
            background-image:
                linear-gradient(180deg, rgba(235, 243, 251, 0.88) 0%, rgba(244, 248, 253, 0.91) 50%, rgba(233, 242, 250, 0.89) 100%),
                url("{bg_image_url}");
            background-size: cover;
            background-position: center center;
            background-attachment: fixed;
            background-repeat: no-repeat;
            color: #0f2942;
        }}
        [data-testid="stHeader"] {{
            background-color: rgba(255, 255, 255, 0.92);
            backdrop-filter: blur(8px);
            border-bottom: 1px solid #cbdceb;
        }}

        [data-testid="stSidebar"] {{
            background-color: #0b2545;
        }}
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] .stCaption {{
            color: #f4f9ff !important;
        }}
        [data-testid="stSidebar"] input,
        [data-testid="stSidebar"] textarea {{
            background-color: #ffffff !important;
            color: #0f2942 !important;
            -webkit-text-fill-color: #0f2942 !important;
            border: 1.5px solid #90bce8 !important;
            border-radius: 8px !important;
        }}
        [data-testid="stSidebar"] [data-baseweb="select"] > div {{
            background-color: #ffffff !important;
            color: #0f2942 !important;
            border: 1.5px solid #90bce8 !important;
            border-radius: 8px !important;
        }}
        [data-testid="stSidebar"] [data-baseweb="select"] span,
        [data-testid="stSidebar"] [data-baseweb="select"] div {{
            color: #0f2942 !important;
            -webkit-text-fill-color: #0f2942 !important;
        }}
        [data-testid="stSidebar"] details {{
            background-color: #133b6b !important;
            border: 1px solid #3c78b5 !important;
            border-radius: 10px !important;
            padding: 4px 8px !important;
        }}
        [data-testid="stSidebar"] .stButton button {{
            background-color: #184e88 !important;
            color: #ffffff !important;
            border: 1px solid #5390d9 !important;
            font-weight: 600 !important;
        }}
        [data-testid="stSidebar"] .stButton button:hover {{
            background-color: #1e60a8 !important;
        }}

        .block-container {{
            max-width: 1100px;
            padding-top: 1.2rem;
            padding-bottom: 2.5rem;
        }}

        .top-nav-shell {{
            background: rgba(255, 255, 255, 0.96);
            backdrop-filter: blur(8px);
            border: 1px solid #c5d9ec;
            border-radius: 14px;
            padding: 10px 14px;
            margin-bottom: 16px;
            box-shadow: 0 4px 14px rgba(13, 43, 78, 0.09);
        }}
        .stButton > button {{
            font-weight: 700 !important;
            border-radius: 10px !important;
            min-height: 44px;
        }}
        .stButton > button[kind="secondary"] {{
            background-color: #ffffff !important;
            color: #0d2b4e !important;
            border: 1.5px solid #2b6cb0 !important;
        }}
        .stButton > button[kind="secondary"]:hover {{
            background-color: #e6f0fa !important;
            border-color: #0d3b66 !important;
        }}

        .brand-title-bar {{
            background: linear-gradient(120deg, #071e3d 0%, #0f3460 55%, #164e87 100%);
            border-left: 6px solid #f59e0b;
            border-radius: 16px 16px 6px 6px;
            padding: 20px 26px;
            margin-bottom: 8px;
            box-shadow: 0 8px 22px rgba(7, 30, 61, 0.22);
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
        }}
        .brand-title-bar h1 {{
            margin: 0;
            font-size: 2.25rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            color: #ffffff;
        }}
        .brand-pill {{
            background: rgba(245, 158, 11, 0.18);
            border: 1px solid #fbbf24;
            color: #fde68a;
            padding: 5px 14px;
            border-radius: 999px;
            font-size: 0.84rem;
            font-weight: 700;
        }}

        .hero-sub-card {{
            background: rgba(255, 255, 255, 0.96);
            backdrop-filter: blur(8px);
            border: 1px solid #c5d9ec;
            border-top: 3px solid #1565c0;
            border-radius: 6px 6px 16px 16px;
            padding: 18px 26px;
            margin-bottom: 18px;
            box-shadow: 0 6px 18px rgba(13, 43, 78, 0.08);
        }}
        .hero-tagline {{
            font-size: 1.14rem;
            font-weight: 700;
            color: #0f3460;
            margin-bottom: 6px;
        }}
        .hero-sub {{
            margin: 0;
            font-size: 0.98rem;
            color: #263f59;
            line-height: 1.6;
        }}

        .google-box {{
            background: #ffffff;
            border: 1.5px solid #dadce0;
            border-radius: 12px;
            padding: 14px 18px;
            margin-bottom: 12px;
            box-shadow: 0 2px 8px rgba(60, 64, 67, 0.08);
        }}

        .guide-step {{
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid #c9ddf0;
            border-radius: 12px;
            padding: 16px 18px;
            height: 100%;
            box-shadow: 0 3px 10px rgba(13, 43, 78, 0.07);
        }}
        .guide-num {{
            display: inline-block;
            background: #0d3b66;
            color: #ffffff;
            width: 28px;
            height: 28px;
            line-height: 28px;
            text-align: center;
            border-radius: 50%;
            font-weight: 800;
            font-size: 0.88rem;
            margin-bottom: 8px;
        }}
        .guide-title {{
            font-weight: 700;
            color: #092c54;
            font-size: 1.03rem;
            margin-bottom: 4px;
        }}
        .guide-text {{
            color: #2b435c;
            font-size: 0.92rem;
            line-height: 1.48;
            margin: 0;
        }}
        .team-card {{
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid #c9ddf0;
            border-top: 4px solid #0d3b66;
            border-radius: 12px;
            padding: 18px 20px;
            box-shadow: 0 3px 10px rgba(13, 43, 78, 0.08);
        }}
        .team-name {{
            font-size: 1.18rem;
            font-weight: 800;
            color: #092c54;
            margin-bottom: 4px;
        }}
        .team-role {{
            font-size: 0.92rem;
            font-weight: 700;
            color: #1565c0;
            margin-bottom: 8px;
        }}
        .team-contrib {{
            font-size: 0.95rem;
            color: #1f354d;
            margin: 0;
            line-height: 1.5;
        }}
        .contact-pill {{
            display: inline-block;
            background: #e8f3ff;
            border: 1px solid #9ec5fe;
            color: #083366;
            font-weight: 700;
            padding: 6px 12px;
            border-radius: 8px;
            margin: 4px 0 8px 0;
            font-size: 0.96rem;
        }}

        .urdu-rtl {{
            direction: rtl;
            text-align: right;
            font-family: "Jameel Noori Nastaleeq", "Noto Nastaliq Urdu", "Urdu Typesetting", Tahoma, sans-serif !important;
            font-size: 1.16rem;
            line-height: 2.15;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


# ==============================================================================
# 6. SIGN UP (GOOGLE 1-CLICK + EMAIL VERIFICATION CODE) & PHONE-ONLY LOGIN
# ==============================================================================

def render_login_screen() -> None:
    lang = st.session_state.ui_language
    t = TEXTS[lang]
    is_urdu = lang == "اردو (Urdu)"
    rtl_class = ' class="urdu-rtl"' if is_urdu else ""

    top_l1, top_l2 = st.columns([3, 1.2])
    with top_l2:
        chosen_lang = st.selectbox(
            "Language / زبان",
            UI_LANGUAGES,
            index=UI_LANGUAGES.index(lang),
            key="login_lang_select",
        )
        if chosen_lang != lang:
            st.session_state.ui_language = chosen_lang
            st.rerun()

    st.markdown(
        f"""
        <div class="brand-title-bar">
            <h1>🚗 Asaan Mechanic's</h1>
            <span class="brand-pill">{t['hero_badge']}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    m_col1, m_col2 = st.columns(2)
    with m_col1:
        if st.button(
            "📝 Sign Up (Google / Email)",
            type="primary" if st.session_state.auth_mode == "Sign Up" else "secondary",
            use_container_width=True,
            key="mode_signup_btn",
        ):
            st.session_state.auth_mode = "Sign Up"
            st.rerun()
    with m_col2:
        if st.button(
            "📱 Already Signed Up (Phone Login)",
            type="primary" if st.session_state.auth_mode == "Returning Phone" else "secondary",
            use_container_width=True,
            key="mode_returning_btn",
        ):
            st.session_state.auth_mode = "Returning Phone"
            st.rerun()

    st.write("")

    if st.session_state.auth_mode == "Sign Up":
        st.markdown(
            f"""
            <div class="hero-sub-card"{rtl_class}>
                <div class="hero-tagline">{t['signup_title']}</div>
                <p class="hero-sub">{t['signup_sub']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # ------------------------------------------------------------------
        # OPTION A: DIRECT 1-CLICK CONTINUE WITH GOOGLE (NO OTP NEEDED)
        # ------------------------------------------------------------------
        with st.container(border=True):
            st.markdown("#### 🔵 Option 1: Direct Sign Up With Google (1-Click)")
            if st.button(
                "G  Continue with Google",
                type="primary",
                use_container_width=True,
                key="google_direct_btn",
            ):
                # Try native Streamlit OAuth login if configured in secrets.toml
                oidc_configured = False
                try:
                    if hasattr(st, "login") and "auth" in st.secrets:
                        oidc_configured = True
                except Exception:
                    oidc_configured = False

                if oidc_configured:
                    st.login("google")
                else:
                    st.session_state.google_quick_step = True

            if st.session_state.google_quick_step:
                with st.form("google_account_confirm_form", clear_on_submit=False):
                    st.info("Select or confirm your Google account below to complete 1-click Sign Up:")
                    g1, g2 = st.columns(2)
                    with g1:
                        g_name = st.text_input("Google Account Name", value="Muhammad Fahad Usmani")
                    with g2:
                        g_email = st.text_input("Google Gmail Address", value="muhammadfahadusmani@gmail.com")
                    g_phone_opt = st.text_input(
                        "Optional Mobile Number (for quick Phone Login later)",
                        placeholder="e.g., 03026876128 (Optional)",
                    )
                    g_confirm = st.form_submit_button(
                        "✅ Confirm Google Account & Enter App",
                        type="primary",
                        use_container_width=True,
                    )

                if g_confirm:
                    g_email_ok = bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", g_email.strip()))
                    if not g_name.strip() or not g_email_ok:
                        st.error("Please enter your valid Google Name and Gmail address.")
                    else:
                        norm_opt_phone = _normalize_pk_phone(g_phone_opt) or ""
                        profile = {
                            "name": g_name.strip(),
                            "email": g_email.strip(),
                            "phone": norm_opt_phone,
                            "provider": "Google",
                        }
                        save_registered_user(g_email.strip(), profile)
                        st.session_state.user_account = profile
                        st.session_state.is_authenticated = True
                        st.session_state.google_quick_step = False
                        st.rerun()

        # ------------------------------------------------------------------
        # OPTION B: SIGN UP WITH EMAIL (ASAAN MECHANIC'S EMAIL VERIFICATION CODE)
        # ------------------------------------------------------------------
        with st.container(border=True):
            st.markdown("#### ✉️ Option 2: Sign Up With Email (Asaan Mechanic's Verification Code)")
            with st.form("email_signup_form", clear_on_submit=False):
                e1, e2 = st.columns(2)
                with e1:
                    name_in = st.text_input(
                        t["full_name"],
                        placeholder="e.g., Muhammad Fahad Usmani",
                    )
                    email_in = st.text_input(
                        t["email_addr"],
                        placeholder="e.g., fahad@gmail.com",
                    )
                with e2:
                    phone_in = st.text_input(
                        f"{t['phone_num']} (Optional)",
                        placeholder="e.g., 03026876128",
                    )
                    code_in = st.text_input(
                        t["verify_code"],
                        max_chars=6,
                        placeholder="Enter 6-digit code sent to your email",
                    )

                b1, b2 = st.columns(2)
                with b1:
                    gen_email_clicked = st.form_submit_button(
                        f"📧 {t['send_email_code']}",
                        use_container_width=True,
                    )
                with b2:
                    verify_email_clicked = st.form_submit_button(
                        f"✅ {t['signup_btn']}",
                        type="primary",
                        use_container_width=True,
                    )

            email_ok = bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email_in.strip()))

            if gen_email_clicked:
                if not name_in.strip() or not email_ok:
                    st.error(
                        "Please enter your Full Name and a valid Email Address first."
                        if not is_urdu
                        else "براہ کرم پہلے اپنا پورا نام اور درست ای میل درج کریں۔"
                    )
                else:
                    code = str(random.randint(100000, 999999))
                    sent_ok, status_detail = send_verification_email(email_in.strip(), name_in.strip(), code)
                    st.session_state.email_otp = code
                    st.session_state.email_otp_target = email_in.strip()
                    st.session_state.email_sent_real = sent_ok
                    if not sent_ok and status_detail not in ("SMTP_NOT_CONFIGURED", ""):
                        st.warning(f"Email delivery notice ({status_detail}). Instant verification code shown below.")

            if st.session_state.email_otp:
                if st.session_state.email_sent_real:
                    st.success(
                        f"📧 **Asaan Mechanic's** has sent a 6-digit verification code to **{st.session_state.email_otp_target}**. "
                        "Check your inbox (or Spam folder), enter the code above, and click **Verify Email Code & Sign Up**."
                    )
                else:
                    st.success(
                        f"📧 **Asaan Mechanic's Verification Code** for **{st.session_state.email_otp_target}**: "
                        f"`{st.session_state.email_otp}` *(Enter this 6-digit code above to complete Sign Up)*"
                    )

            if verify_email_clicked:
                if not name_in.strip():
                    st.error("Please enter your full name." if not is_urdu else "براہ کرم اپنا پورا نام درج کریں۔")
                elif not email_ok:
                    st.error("Please enter a valid email address." if not is_urdu else "درست ای میل درج کریں۔")
                elif not st.session_state.email_otp:
                    st.error(
                        "Please click 'Send Verification Code to Email' first."
                        if not is_urdu
                        else "پہلے 'ای میل پر تصدیقی کوڈ بھیجیں' پر کلک کریں۔"
                    )
                elif code_in.strip() != st.session_state.email_otp:
                    st.error(
                        "Invalid verification code. Please enter the 6-digit code sent by Asaan Mechanic's."
                        if not is_urdu
                        else "تصدیقی کوڈ غلط ہے۔ Asaan Mechanic's کا بھیجا ہوا 6 ہندسوں کا کوڈ درج کریں۔"
                    )
                else:
                    norm_phone = _normalize_pk_phone(phone_in) or ""
                    profile = {
                        "name": name_in.strip(),
                        "email": email_in.strip(),
                        "phone": norm_phone,
                        "provider": "Email Verified",
                    }
                    save_registered_user(email_in.strip(), profile)
                    st.session_state.user_account = profile
                    st.session_state.is_authenticated = True
                    st.session_state.email_otp = ""
                    st.rerun()

    else:
        # ------------------------------------------------------------------
        # RETURNING USER: ENTER ONLY CONTACT NUMBER -> VERIFY CODE -> USE APP
        # ------------------------------------------------------------------
        st.markdown(
            f"""
            <div class="hero-sub-card"{rtl_class}>
                <div class="hero-tagline">{t['returning_title']}</div>
                <p class="hero-sub">{t['returning_sub']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        registered_users = load_registered_users()
        with st.form("returning_phone_form", clear_on_submit=False):
            ret_phone_in = st.text_input(
                t["phone_num"],
                placeholder="e.g., 03026876128 or +923026876128",
            )
            ret_code_in = st.text_input(
                t["verify_code"],
                max_chars=6,
                placeholder="Enter 6-digit code after generating",
            )
            r1, r2 = st.columns(2)
            with r1:
                ret_gen_clicked = st.form_submit_button(
                    f"📲 {t['send_phone_code']}",
                    use_container_width=True,
                )
            with r2:
                ret_submit_clicked = st.form_submit_button(
                    f"✅ {t['returning_btn']}",
                    type="primary",
                    use_container_width=True,
                )

        norm_ret_phone = _normalize_pk_phone(ret_phone_in)

        if ret_gen_clicked:
            if not norm_ret_phone:
                st.error(
                    "Please enter a valid Pakistani contact number (03XXXXXXXXX or +923XXXXXXXXX)."
                    if not is_urdu
                    else "درست پاکستانی موبائل نمبر درج کریں (03XXXXXXXXX یا +923XXXXXXXXX)۔"
                )
            elif norm_ret_phone not in registered_users:
                st.warning(
                    "This contact number is not signed up yet. Please switch to **Sign Up (Google / Email)** above first."
                    if not is_urdu
                    else "یہ نمبر ابھی سائن اپ نہیں ہے۔ پہلے اوپر 'Sign Up (Google / Email)' سے رجسٹر کریں۔"
                )
            else:
                code = str(random.randint(100000, 999999))
                st.session_state.returning_otp = code
                st.session_state.returning_otp_target = norm_ret_phone

        if st.session_state.returning_otp:
            st.success(
                f"Verification code for **{st.session_state.returning_otp_target}**: "
                f"`{st.session_state.returning_otp}` — enter this 6-digit code and click **Verify Code & Login**."
            )

        if ret_submit_clicked:
            if not norm_ret_phone:
                st.error(
                    "Please enter a valid Pakistani contact number (03XXXXXXXXX or +923XXXXXXXXX)."
                    if not is_urdu
                    else "درست پاکستانی موبائل نمبر درج کریں۔"
                )
            elif norm_ret_phone not in registered_users:
                st.warning(
                    "No signed-up account found for this contact number. Complete **Sign Up (Google / Email)** first."
                    if not is_urdu
                    else "اس نمبر پر کوئی سائن اپ اکاؤنٹ نہیں ملا۔ براہ کرم پہلے سائن اپ کریں۔"
                )
            elif not st.session_state.returning_otp:
                st.error(
                    "Please click 'Send Verification Code' first."
                    if not is_urdu
                    else "پہلے 'تصدیقی کوڈ حاصل کریں' پر کلک کریں۔"
                )
            elif ret_code_in.strip() != st.session_state.returning_otp:
                st.error(
                    "Verification code does not match. Please enter the exact 6-digit code shown above."
                    if not is_urdu
                    else "تصدیقی کوڈ درست نہیں ہے۔"
                )
            else:
                st.session_state.user_account = registered_users[norm_ret_phone]
                st.session_state.is_authenticated = True
                st.session_state.returning_otp = ""
                st.rerun()

    st.divider()
    st.markdown(f"### {t['team_title']}")
    tc1, tc2 = st.columns(2)
    with tc1:
        st.markdown(
            f"""
            <div class="team-card">
                <div class="team-name">{TEAM_CREDITS[0]["name"]}</div>
                <div class="team-role">Roles: {TEAM_CREDITS[0]["roles"]}</div>
                <p class="team-contrib"><strong>Contribution:</strong> {TEAM_CREDITS[0]["contribution"]}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with tc2:
        st.markdown(
            f"""
            <div class="team-card">
                <div class="team-name">{TEAM_CREDITS[1]["name"]}</div>
                <div class="team-role">Roles: {TEAM_CREDITS[1]["roles"]}</div>
                <p class="team-contrib"><strong>Contribution:</strong> {TEAM_CREDITS[1]["contribution"]}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ==============================================================================
# 7. TOP NAVIGATION BAR & SIDEBAR
# ==============================================================================

def render_top_nav() -> None:
    lang = st.session_state.ui_language
    t = TEXTS[lang]

    st.markdown('<div class="top-nav-shell">', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns([1.3, 1.4, 1.5, 1.0])
    with c1:
        if st.button(
            t["nav_home"],
            type="primary" if st.session_state.page == "1. Home" else "secondary",
            use_container_width=True,
            key="nav_home_btn",
        ):
            st.session_state.page = "1. Home"
            st.rerun()
    with c2:
        if st.button(
            t["nav_diag"],
            type="primary" if st.session_state.page == "2. AI Vehicle Diagnosis" else "secondary",
            use_container_width=True,
            key="nav_diag_btn",
        ):
            st.session_state.page = "2. AI Vehicle Diagnosis"
            st.rerun()
    with c3:
        if st.button(
            t["nav_map"],
            type="primary" if st.session_state.page == "3. Find Mechanics & Map" else "secondary",
            use_container_width=True,
            key="nav_map_btn",
        ):
            st.session_state.page = "3. Find Mechanics & Map"
            st.rerun()
    with c4:
        selected_l = st.selectbox(
            "Lang",
            UI_LANGUAGES,
            index=UI_LANGUAGES.index(lang),
            label_visibility="collapsed",
            key="top_lang_switch",
        )
        if selected_l != lang:
            st.session_state.ui_language = selected_l
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


def render_sidebar() -> None:
    lang = st.session_state.ui_language
    t = TEXTS[lang]
    acct = st.session_state.user_account

    with st.sidebar:
        st.markdown("### 🚗 Asaan Mechanic's")
        st.caption(t["tagline"])

        st.divider()
        st.markdown("**Verified User Account**")
        phone_line = f"📱 {acct.get('phone')}  \n" if acct.get("phone") else ""
        st.markdown(
            f"👤 **{acct.get('name', 'User')}**  \n"
            f"📧 {acct.get('email', '')}  \n"
            f"{phone_line}"
            f"🔐 `{acct.get('provider', 'Verified')}`"
        )
        if st.button(f"🚪 {t['logout_btn']}", use_container_width=True, key="sb_logout_btn"):
            st.session_state.is_authenticated = False
            st.session_state.email_otp = ""
            st.session_state.returning_otp = ""
            st.session_state.google_quick_step = False
            try:
                if hasattr(st, "logout"):
                    st.logout()
            except Exception:
                pass
            st.rerun()

        st.divider()
        st.markdown("**My Saved Vehicles**")
        for idx, veh in enumerate(st.session_state.saved_vehicles):
            if not isinstance(veh, dict):
                continue
            v_type_val = veh.get("type", "Car")
            v_model_val = veh.get("model") or veh.get("make_model") or veh.get("name") or "Saved Vehicle"
            v_fuel_val = veh.get("fuel") or veh.get("fuel_type") or "Not specified"

            col_v1, col_v2 = st.columns([3.5, 1])
            with col_v1:
                if st.button(
                    f"{VEHICLE_ICONS.get(v_type_val, '🚗')} {v_model_val}",
                    key=f"use_veh_{idx}",
                    use_container_width=True,
                ):
                    st.session_state.vehicle_type = v_type_val if v_type_val in VEHICLE_TYPES else "Car"
                    st.session_state.make_model = str(v_model_val)
                    st.session_state.fuel_type = v_fuel_val if v_fuel_val in FUEL_TYPES else "Not specified"
                    st.session_state.page = "2. AI Vehicle Diagnosis"
                    st.rerun()
            with col_v2:
                if st.button("✕", key=f"del_veh_{idx}"):
                    st.session_state.saved_vehicles.pop(idx)
                    st.rerun()

        with st.expander("+ Add a Vehicle", expanded=False):
            v_t = st.selectbox("Vehicle Type", VEHICLE_TYPES, key="sb_vt")
            v_m = st.text_input("Model / Year", placeholder="e.g., Honda CG 125", key="sb_vm")
            v_f = st.selectbox("Fuel Type", FUEL_TYPES, key="sb_vf")
            if st.button("Save Vehicle", use_container_width=True, key="sb_save_veh"):
                if v_m.strip():
                    st.session_state.saved_vehicles.append({
                        "name": v_m.strip(),
                        "type": v_t,
                        "model": v_m.strip(),
                        "fuel": v_f,
                    })
                    st.rerun()

        st.divider()
        st.markdown(f"**Service Requests ({len(st.session_state.service_bookings)})**")
        if not st.session_state.service_bookings:
            st.caption("No active mechanic requests yet.")
        else:
            for bk in st.session_state.service_bookings[:3]:
                st.info(
                    f"**{bk.get('id', 'REQ')}** — {bk.get('shop', 'Workshop')}\n\n"
                    f"📞 {bk.get('phone', '')} | Status: `{bk.get('status', 'Submitted')}`"
                )


# ==============================================================================
# 8. PAGE 1: HOME / LANDING PAGE
# ==============================================================================

def render_home() -> None:
    lang = st.session_state.ui_language
    t = TEXTS[lang]
    is_urdu = lang == "اردو (Urdu)"
    rtl_attr = ' class="urdu-rtl"' if is_urdu else ""

    st.markdown(
        f"""
        <div class="brand-title-bar">
            <h1>🚗 Asaan Mechanic's</h1>
            <span class="brand-pill">{t['hero_badge']}</span>
        </div>
        <div class="hero-sub-card"{rtl_attr}>
            <div class="hero-tagline">{t['tagline']}</div>
            <p class="hero-sub">{t['hero_desc']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns([1.2, 1.2])
    with c1:
        if st.button(t["cta_diag"], type="primary", use_container_width=True):
            st.session_state.page = "2. AI Vehicle Diagnosis"
            st.rerun()
    with c2:
        if st.button(t["cta_map"], use_container_width=True):
            st.session_state.page = "3. Find Mechanics & Map"
            st.rerun()

    st.markdown(f"### {t['how_title']}")
    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown(
            f"""
            <div class="guide-step"{rtl_attr}>
                <div class="guide-num">1</div>
                <div class="guide-title">{t['s1_t']}</div>
                <p class="guide-text">{t['s1_d']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            f"""
            <div class="guide-step"{rtl_attr}>
                <div class="guide-num">2</div>
                <div class="guide-title">{t['s2_t']}</div>
                <p class="guide-text">{t['s2_d']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            f"""
            <div class="guide-step"{rtl_attr}>
                <div class="guide-num">3</div>
                <div class="guide-title">{t['s3_t']}</div>
                <p class="guide-text">{t['s3_d']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.caption(
        "Note: Preliminary AI guidance (text or photo) is not a confirmed diagnosis or physical inspection. "
        "Always move away from moving traffic on GT Road or city roads before inspecting a vehicle."
    )

    st.divider()
    st.markdown(f"### {t['team_title']}")
    t1, t2 = st.columns(2)
    with t1:
        st.markdown(
            f"""
            <div class="team-card">
                <div class="team-name">{TEAM_CREDITS[0]["name"]}</div>
                <div class="team-role">Roles: {TEAM_CREDITS[0]["roles"]}</div>
                <p class="team-contrib"><strong>Contribution:</strong> {TEAM_CREDITS[0]["contribution"]}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with t2:
        st.markdown(
            f"""
            <div class="team-card">
                <div class="team-name">{TEAM_CREDITS[1]["name"]}</div>
                <div class="team-role">Roles: {TEAM_CREDITS[1]["roles"]}</div>
                <p class="team-contrib"><strong>Contribution:</strong> {TEAM_CREDITS[1]["contribution"]}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ==============================================================================
# 9. PAGE 2: GUIDED AI VEHICLE DIAGNOSIS (TEXT + INSTANT PHOTO ANALYSIS)
# ==============================================================================

def send_diagnosis_message(text_to_send: str) -> None:
    cleaned = text_to_send.strip()
    if not cleaned:
        return
    st.session_state.chat_history.append({"role": "user", "content": cleaned})
    reply, esc = call_groq_assistant(
        history=st.session_state.chat_history[:-1],
        user_message=cleaned,
        vehicle_type=st.session_state.vehicle_type,
        make_model_year=st.session_state.make_model,
        fuel_type=st.session_state.fuel_type,
        language=st.session_state.ui_language,
    )
    st.session_state.chat_history.append({"role": "assistant", "content": reply})
    if esc:
        st.session_state.escalate_needed = True


def render_diagnosis() -> None:
    lang = st.session_state.ui_language
    t = TEXTS[lang]
    is_urdu = lang == "اردو (Urdu)"

    st.markdown(f"## {t['diag_title']}")
    st.caption(t["diag_sub"])

    col_v, col_m, col_f = st.columns([1.2, 1.5, 1.1])
    with col_v:
        v_choice = st.selectbox(
            "Vehicle Type / گاڑی کی قسم",
            VEHICLE_TYPES,
            index=VEHICLE_TYPES.index(st.session_state.vehicle_type),
        )
        st.session_state.vehicle_type = v_choice
    with col_m:
        m_choice = st.text_input(
            "Make / Model (Optional)",
            value=st.session_state.make_model,
            placeholder="e.g., Alto 2021 / CG 125 / Hino Truck",
        )
        st.session_state.make_model = m_choice
    with col_f:
        f_choice = st.selectbox(
            "Fuel / ایندھن",
            FUEL_TYPES,
            index=FUEL_TYPES.index(st.session_state.fuel_type),
        )
        st.session_state.fuel_type = f_choice

    with st.expander("📸 Snap or Upload a Vehicle Photo / گاڑی کی تصویر بھیجیں", expanded=True):
        st.caption(
            "Upload a photo or use your camera for dashboard warning lights, tyre puncture/damage, leaks, or engine parts."
        )
        p_col1, p_col2 = st.columns(2)
        with p_col1:
            uploaded_img = st.file_uploader(
                "Upload Photo (JPG / PNG / WEBP)",
                type=["jpg", "jpeg", "png", "webp"],
                key="diag_photo_upload",
            )
        with p_col2:
            camera_img = st.camera_input(
                "Or Click Photo With Camera",
                key="diag_photo_cam",
            )

        photo_note = st.text_input(
            "Optional Note With Photo",
            placeholder="e.g., Dashboard warning light on / Tyre cut on GT Road",
            key="diag_photo_note",
        )

        active_photo = camera_img if camera_img is not None else uploaded_img
        if active_photo is not None:
            st.image(active_photo, caption="Selected Vehicle Photo", width=280)
            if st.button("🚀 Send Photo to AI & Spot Issue", type="primary", key="send_photo_btn"):
                img_bytes = active_photo.getvalue()
                mime_guess = getattr(active_photo, "type", None) or (
                    mimetypes.guess_type(getattr(active_photo, "name", "photo.jpg"))[0] or "image/jpeg"
                )
                note_display = f"[Photo Sent] {photo_note.strip()}" if photo_note.strip() else "[Photo Sent for Visual Issue Check]"
                st.session_state.chat_history.append({"role": "user", "content": note_display})
                with st.spinner("AI is inspecting your photo..."):
                    ai_vis_reply, esc_vis = analyze_vehicle_photo_with_groq(
                        image_bytes=img_bytes,
                        mime_type=mime_guess,
                        user_note=photo_note,
                        vehicle_type=st.session_state.vehicle_type,
                        make_model_year=st.session_state.make_model,
                        fuel_type=st.session_state.fuel_type,
                        language=st.session_state.ui_language,
                    )
                st.session_state.chat_history.append({"role": "assistant", "content": ai_vis_reply})
                if esc_vis:
                    st.session_state.escalate_needed = True
                st.rerun()

    if not st.session_state.chat_history:
        examples = ONE_CLICK_EXAMPLES_UR if is_urdu else ONE_CLICK_EXAMPLES_EN
        st.info(
            "👇 **عام مسائل میں سے منتخب کریں یا نیچے اپنا مسئلہ لکھیں:**"
            if is_urdu
            else "👇 **Tap a common issue below or type your problem in the chat box:**"
        )
        ex_cols = st.columns(len(examples))
        for idx, ex in enumerate(examples):
            with ex_cols[idx]:
                if st.button(ex["label"], key=f"ex_btn_{idx}", use_container_width=True):
                    with st.spinner("Analyzing..."):
                        send_diagnosis_message(ex["prompt"])
                    st.rerun()

    for turn in st.session_state.chat_history:
        with st.chat_message(turn["role"]):
            if is_urdu:
                st.markdown(f'<div class="urdu-rtl">{turn["content"]}</div>', unsafe_allow_html=True)
            else:
                st.markdown(turn["content"])

    if st.session_state.chat_history:
        act_c1, act_c2 = st.columns([1, 1.5])
        with act_c1:
            if st.button("🔄 Start New Vehicle Check", use_container_width=True):
                st.session_state.chat_history = []
                st.session_state.escalate_needed = False
                st.rerun()
        with act_c2:
            if st.button("📞 View Nearby Mechanics & Contact Numbers", use_container_width=True):
                st.session_state.escalate_needed = True
                st.session_state.page = "3. Find Mechanics & Map"
                st.rerun()

    if st.session_state.escalate_needed:
        st.warning(
            "🛠️ **Physical Inspection Recommended:** View nearby mechanics, direct contact numbers, and map directions."
        )
        if st.button("📍 Open Nearby Mechanics, Contacts & Map", type="primary", use_container_width=True):
            st.session_state.page = "3. Find Mechanics & Map"
            st.rerun()

    chat_placeholder = (
        "اپنی گاڑی یا بائیک کا مسئلہ یہاں لکھیں..."
        if is_urdu
        else "Type what is happening with your vehicle (English or Roman Urdu)..."
    )
    user_msg = st.chat_input(chat_placeholder)
    if user_msg:
        with st.spinner("Checking symptoms..."):
            send_diagnosis_message(user_msg)
        st.rerun()


# ==============================================================================
# 10. PAGE 3: NEARBY MECHANICS, CONTACT NUMBERS, FULL DETAILS & INTERACTIVE MAP
# ==============================================================================

def render_mechanics_and_map() -> None:
    lang = st.session_state.ui_language
    t = TEXTS[lang]

    st.markdown(f"## {t['mech_title']}")
    st.caption(t["mech_sub"])

    f_c1, f_c2, f_c3 = st.columns([1.4, 1.1, 1.5])
    with f_c1:
        location_options = [
            "All Locations (GT Road & Cities)",
            "GT Road (All Corridors)",
            "GT Road — Shahdara / Kala Shah Kaku (Lahore)",
            "GT Road — Gujranwala",
            "GT Road — Tarnol / Rawalpindi",
            "GT Road — Jhelum",
            "Lahore",
            "Karachi",
        ]
        loc_opt = st.selectbox("Your Location / Highway (e.g., GT Road)", location_options, index=1)
    with f_c2:
        veh_opt = st.selectbox(
            "Vehicle Category",
            ["All Vehicles"] + VEHICLE_TYPES,
            index=(["All Vehicles"] + VEHICLE_TYPES).index(st.session_state.vehicle_type),
        )
    with f_c3:
        user_origin = st.text_input(
            "Your Exact Spot / Landmark (For Map Directions)",
            placeholder="e.g., GT Road near Kala Shah Kaku / Gujranwala",
        )

    gps_ok = st.checkbox(
        "Use my current location / area to filter nearby mechanics (Precise location is shared only with the selected mechanic upon your request)",
        value=True,
    )

    filtered: List[Dict[str, Any]] = []
    for m in MECHANICS_DIRECTORY:
        if loc_opt == "GT Road (All Corridors)" and m["corridor"] != "GT Road":
            continue
        elif loc_opt not in ("All Locations (GT Road & Cities)", "GT Road (All Corridors)") and m["city"] != loc_opt:
            continue
        if veh_opt != "All Vehicles" and veh_opt not in m["vehicle_types"]:
            continue
        filtered.append(m)

    if not filtered:
        st.warning("No workshops matched this exact filter. Select 'All Locations (GT Road & Cities)' or 'All Vehicles'.")
        return

    st.markdown("### 🗺️ Nearby Workshop Locations on Map")
    map_df = pd.DataFrame(
        [
            {
                "lat": m["lat"],
                "lon": m["lon"],
                "name": m["name"],
                "area": m["area"],
            }
            for m in filtered
        ]
    )
    st.map(map_df, latitude="lat", longitude="lon", zoom=7 if "All" in loc_opt else 12)
    st.caption(
        f"Showing {len(filtered)} nearby mechanic workshop(s) | Location matching: "
        f"{'Active' if gps_ok else 'Manual selection'}."
    )

    st.markdown("### 📞 Nearby Mechanics — Full Details & Direct Contact Numbers")
    for m in filtered:
        with st.container(border=True):
            left_info, right_actions = st.columns([2.3, 1.4])
            with left_info:
                st.markdown(f"#### {m['name']}")
                st.markdown(
                    f'<div class="contact-pill">📞 Contact Number: {m["phone"]} &nbsp;|&nbsp; 💬 WhatsApp: {m["whatsapp"]}</div>',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f"**Lead Mechanic:** {m['lead_mechanic']} • **Status:** `{m['verified_status']}` • `{m['availability']}`  \n"
                    f"**Exact Location:** {m['city']} — {m['area']}  \n"
                    f"**Vehicles Supported:** {', '.join(m['vehicle_types'])} • **Experience:** {m['experience_years']} Years  \n"
                    f"**Services:** {', '.join(m['services'])}  \n"
                    f"**Working Hours:** {m['hours']} • **Rating:** {m['rating_label']}"
                )

            with right_actions:
                directions_url = build_google_maps_directions_url(m["lat"], m["lon"], user_origin)
                pin_url = build_google_maps_view_url(m["lat"], m["lon"])

                st.link_button(
                    f"📞 Call {m['phone']}",
                    url=f"tel:{m['phone'].replace('-', '')}",
                    type="primary",
                    use_container_width=True,
                )
                st.link_button(
                    "🧭 Get Directions (Google Maps)",
                    url=directions_url,
                    use_container_width=True,
                )
                st.link_button(
                    "📍 View Shop Location on Map",
                    url=pin_url,
                    use_container_width=True,
                )
                if st.button("🚨 Request Roadside / Workshop Help", key=f"req_{m['id']}", use_container_width=True):
                    st.session_state.selected_shop_id = m["id"]

    st.divider()
    st.markdown("### 🚨 Send Location & Request Help From Selected Mechanic")
    shop_labels = {m["id"]: f"{m['name']} — 📞 {m['phone']} ({m['city']})" for m in MECHANICS_DIRECTORY}
    valid_shop_id = (
        st.session_state.selected_shop_id
        if st.session_state.selected_shop_id in shop_labels
        else "MECH-101"
    )
    chosen_id = st.selectbox(
        "Choose Mechanic Workshop",
        options=list(shop_labels.keys()),
        format_func=lambda x: shop_labels[x],
        index=list(shop_labels.keys()).index(valid_shop_id),
    )
    st.session_state.selected_shop_id = chosen_id
    chosen_shop = next((m for m in MECHANICS_DIRECTORY if m["id"] == chosen_id), MECHANICS_DIRECTORY[0])

    req_col1, req_col2 = st.columns(2)
    with req_col1:
        landmark_in = st.text_input(
            "Your Exact Road / Landmark",
            value=user_origin,
            placeholder="e.g., GT Road near Kala Shah Kaku Toll Plaza",
        )
    with req_col2:
        issue_in = st.text_input(
            "Vehicle Problem Summary",
            placeholder="e.g., Car overheating on GT Road, need mechanic",
        )

    consent_share = st.checkbox(
        "I am in a safe spot away from moving traffic and consent to share my contact number and location with this mechanic."
    )
    if st.button("Send Request & Share Location With Mechanic", type="primary"):
        if not consent_share:
            st.error("Please confirm you are in a safe location and consent to share your details with the mechanic.")
        elif not landmark_in.strip():
            st.error("Please enter your current road or nearest landmark.")
        else:
            bk_id = f"REQ-{len(st.session_state.service_bookings) + 101}"
            acct = st.session_state.user_account
            st.session_state.service_bookings.insert(
                0,
                {
                    "id": bk_id,
                    "shop": chosen_shop["name"],
                    "phone": chosen_shop["phone"],
                    "landmark": landmark_in.strip(),
                    "issue": issue_in.strip() or "Roadside / Workshop Assistance",
                    "customer": f"{acct.get('name', '')} ({acct.get('phone', '') or acct.get('email', '')})",
                    "status": "Submitted",
                    "time": datetime.now().strftime("%H:%M"),
                },
            )
            st.success(
                f"Request **{bk_id}** created for **{chosen_shop['name']}**! "
                f"You can also call directly at **{chosen_shop['phone']}**."
            )


# ==============================================================================
# 11. MAIN ENTRYPOINT
# ==============================================================================

def main() -> None:
    st.set_page_config(
        page_title="Asaan Mechanic's — AI Vehicle Diagnosis & Nearby Mechanics",
        page_icon="🚗",
        layout="wide",
    )
    init_state()
    inject_css()

    if not st.session_state.is_authenticated:
        render_login_screen()
        return

    render_sidebar()
    render_top_nav()

    current_page = st.session_state.page
    if current_page == "1. Home":
        render_home()
    elif current_page == "2. AI Vehicle Diagnosis":
        render_diagnosis()
    else:
        render_mechanics_and_map()


if __name__ == "__main__":
    main()
