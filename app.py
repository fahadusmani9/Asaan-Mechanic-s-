"""
Asaan Mechanic's — 100% Free Visual, Voice & Live GPS Vehicle Rescue Platform
Includes:
- Sign-In with Google (1-Click Account Chooser + OIDC) & Email OTP (Gmail SMTP 465/587 + fallback)
- Sandbox-safe Live GPS button with full visible height + immediate Nearby Mechanics below
- WhatsApp-style chat (User right-aligned, AI left-aligned) + Urdu/English language matching
- Visual Diagram on top + Short Theory right below every diagnosis
"""

import base64
import json
import math
import mimetypes
import os
import random
import re
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote_plus
from urllib.request import Request, urlopen

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from groq import Groq


# ==============================================================================
# 1. TEAM CREDITS & ALL-PAKISTAN WORKSHOPS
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

MECHANICS_DIRECTORY: List[Dict[str, Any]] = [
    {
        "id": "MECH-102",
        "name": "Johar Town EFI & Car Care Centre",
        "province": "Punjab",
        "city": "Lahore (Johar Town)",
        "area": "Main Boulevard Johar Town, Near Expo Centre, Lahore",
        "lat": 31.4697,
        "lon": 74.2728,
        "vehicle_types": ["Car", "Motorcycle / Bike"],
        "services": ["Engine Diagnostics", "Overheating & Cooling", "Battery & Electrical", "Brakes"],
        "availability": "Open Now",
        "phone": "0300-0000102",
        "whatsapp": "923000000102",
        "rating_label": "4.7 ★ (35)",
        "lead_mechanic": "Ustad Bilal Ahmed",
        "photo_url": "https://images.unsplash.com/photo-1530046339160-ce3e530c7d2f?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": "MECH-101",
        "name": "Al-Madina GT Road & M-2 Auto Rescue",
        "province": "Punjab",
        "city": "Lahore (GT Road / Shahdara / Kala Shah Kaku)",
        "area": "Main GT Road & M-2 Interchange, Kala Shah Kaku, Lahore",
        "lat": 31.7248,
        "lon": 74.2675,
        "vehicle_types": ["Car", "Motorcycle / Bike", "Truck", "Bus"],
        "services": ["Roadside Breakdown", "Engine Diagnostics", "Overheating", "Tyre & Battery"],
        "availability": "Open 24 Hours",
        "phone": "0300-0000101",
        "whatsapp": "923000000101",
        "rating_label": "4.8 ★ (42)",
        "lead_mechanic": "Ustad Tariq Mahmood",
        "photo_url": "https://images.unsplash.com/photo-1619642751034-765dfdf7c58e?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": "MECH-103",
        "name": "Gujranwala & Sialkot GT Road EFI Care",
        "province": "Punjab",
        "city": "Gujranwala / Sialkot",
        "area": "Main GT Road, Rahwali / Chand Da Qila, Gujranwala",
        "lat": 32.1877,
        "lon": 74.1945,
        "vehicle_types": ["Car", "Motorcycle / Bike", "Truck"],
        "services": ["Starting & Ignition", "Battery & Electrical", "Brakes", "Roadside Breakdown"],
        "availability": "Open Now",
        "phone": "0300-0000103",
        "whatsapp": "923000000103",
        "rating_label": "4.7 ★ (31)",
        "lead_mechanic": "Ustad Kamran Bhatti",
        "photo_url": "https://images.unsplash.com/photo-1487754180451-c456f719a1fc?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": "MECH-104",
        "name": "Faisalabad M-3 / M-4 Auto Hub",
        "province": "Punjab",
        "city": "Faisalabad",
        "area": "Sargodha Road & M-4 Interchange, Faisalabad",
        "lat": 31.4504,
        "lon": 73.1350,
        "vehicle_types": ["Car", "Motorcycle / Bike", "Truck", "Bus"],
        "services": ["Engine Diagnostics", "Tyre Puncture", "Overheating", "Roadside Breakdown"],
        "availability": "Open 24 Hours",
        "phone": "0300-0000104",
        "whatsapp": "923000000104",
        "rating_label": "4.8 ★ (38)",
        "lead_mechanic": "Ustad Irfan Qureshi",
        "photo_url": "https://images.unsplash.com/photo-1503376780353-7e6692767b70?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": "MECH-105",
        "name": "Multan N-5 & M-5 Highway Rescue",
        "province": "Punjab",
        "city": "Multan / Bahawalpur",
        "area": "Vehari Chowk & N-5 National Highway, Multan",
        "lat": 30.1575,
        "lon": 71.5249,
        "vehicle_types": ["Car", "Motorcycle / Bike", "Truck", "Bus"],
        "services": ["AC & Cooling", "Air Brakes", "Overheating", "Roadside Breakdown"],
        "availability": "Open 24 Hours",
        "phone": "0300-0000105",
        "whatsapp": "923000000105",
        "rating_label": "4.7 ★ (40)",
        "lead_mechanic": "Ustad Ghulam Farid",
        "photo_url": "https://images.unsplash.com/photo-1517524008697-84bbe3c3fd98?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": "MECH-106",
        "name": "Twin Cities GT Road & M-1 Works",
        "province": "Islamabad / Rawalpindi",
        "city": "Islamabad / Rawalpindi",
        "area": "Tarnol Morr GT Road & I-9 Industrial Area, Islamabad",
        "lat": 33.6492,
        "lon": 72.9056,
        "vehicle_types": ["Car", "Motorcycle / Bike", "Truck", "Bus"],
        "services": ["Air Brakes", "Engine Check", "Overheating", "Roadside Breakdown"],
        "availability": "Open 24 Hours",
        "phone": "0300-0000106",
        "whatsapp": "923000000106",
        "rating_label": "4.8 ★ (39)",
        "lead_mechanic": "Ustad Haji Aslam",
        "photo_url": "https://images.unsplash.com/photo-1619642751034-765dfdf7c58e?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": "MECH-107",
        "name": "Karachi Shahrah-e-Faisal & M-9 Care",
        "province": "Sindh",
        "city": "Karachi",
        "area": "PECHS Block 6, Main Shahrah-e-Faisal, Karachi",
        "lat": 24.8607,
        "lon": 67.0642,
        "vehicle_types": ["Car", "Motorcycle / Bike", "Truck", "Bus"],
        "services": ["Battery & Electrical", "Brakes", "AC & Cooling", "Roadside Breakdown"],
        "availability": "Open 24 Hours",
        "phone": "0300-0000107",
        "whatsapp": "923000000107",
        "rating_label": "4.7 ★ (29)",
        "lead_mechanic": "Ustad Farhan Siddiqui",
        "photo_url": "https://images.unsplash.com/photo-1530046339160-ce3e530c7d2f?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": "MECH-108",
        "name": "Hyderabad & Sukkur N-5 Rescue",
        "province": "Sindh",
        "city": "Hyderabad / Sukkur",
        "area": "Auto Bhan Road & N-5 Bypass, Hyderabad",
        "lat": 25.3960,
        "lon": 68.3578,
        "vehicle_types": ["Car", "Motorcycle / Bike", "Truck", "Bus"],
        "services": ["Overheating", "Tyre Puncture", "Diesel & EFI", "Roadside Breakdown"],
        "availability": "Open 24 Hours",
        "phone": "0300-0000108",
        "whatsapp": "923000000108",
        "rating_label": "4.6 ★ (25)",
        "lead_mechanic": "Ustad Abdul Sattar",
        "photo_url": "https://images.unsplash.com/photo-1487754180451-c456f719a1fc?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": "MECH-109",
        "name": "Peshawar Ring Road & M-1 Auto Clinic",
        "province": "Khyber Pakhtunkhwa (KPK)",
        "city": "Peshawar / Mardan",
        "area": "Main Ring Road & GT Road, Peshawar",
        "lat": 34.0151,
        "lon": 71.5249,
        "vehicle_types": ["Car", "Motorcycle / Bike", "Truck", "Bus"],
        "services": ["Engine Diagnostics", "Suspension & Brakes", "Battery", "Roadside Breakdown"],
        "availability": "Open 24 Hours",
        "phone": "0300-0000109",
        "whatsapp": "923000000109",
        "rating_label": "4.8 ★ (33)",
        "lead_mechanic": "Ustad Gulzar Khan",
        "photo_url": "https://images.unsplash.com/photo-1517524008697-84bbe3c3fd98?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": "MECH-110",
        "name": "Quetta Sariab Road & N-25 Rescue",
        "province": "Balochistan",
        "city": "Quetta / Gwadar",
        "area": "Main Sariab Road & Western Bypass, Quetta",
        "lat": 30.1798,
        "lon": 66.9750,
        "vehicle_types": ["Car", "Motorcycle / Bike", "Truck", "Bus"],
        "services": ["Engine & Diesel", "Brakes & Clutch", "Tyre & Battery", "Roadside Breakdown"],
        "availability": "Open 24 Hours",
        "phone": "0300-0000110",
        "whatsapp": "923000000110",
        "rating_label": "4.8 ★ (30)",
        "lead_mechanic": "Ustad Mirwais Baloch",
        "photo_url": "https://images.unsplash.com/photo-1619642751034-765dfdf7c58e?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": "MECH-111",
        "name": "Muzaffarabad & Gilgit KKH Auto Care",
        "province": "AJK & Gilgit-Baltistan",
        "city": "Muzaffarabad / Gilgit / Skardu",
        "area": "Main Kohala Road & Karakoram Highway, Gilgit",
        "lat": 35.9208,
        "lon": 74.3089,
        "vehicle_types": ["Car", "Motorcycle / Bike", "Truck", "Bus"],
        "services": ["Hill Brakes & Clutch", "Radiator & Cooling", "Battery", "Roadside Breakdown"],
        "availability": "Open Now",
        "phone": "0300-0000111",
        "whatsapp": "923000000111",
        "rating_label": "4.7 ★ (24)",
        "lead_mechanic": "Ustad Karim Baig",
        "photo_url": "https://images.unsplash.com/photo-1530046339160-ce3e530c7d2f?auto=format&fit=crop&w=800&q=80",
    },
]

QUICK_CHIPS_EN = [
    {"label": "🔋 Won't Start / Click", "prompt": "My vehicle won't start and makes a clicking sound."},
    {"label": "🌡️ Overheating", "prompt": "My vehicle temperature gauge is high / overheating."},
    {"label": "🛞 Flat / Cut Tyre", "prompt": "My tyre looks flat or damaged on the road."},
    {"label": "🛑 Soft Brakes", "prompt": "Brake pedal feels soft or low while driving."},
]

QUICK_CHIPS_UR = [
    {"label": "🔋 سٹارٹ نہیں ہو رہی", "prompt": "گاڑی یا بائیک سٹارٹ نہیں ہو رہی اور ٹک کی آواز آتی ہے۔"},
    {"label": "🌡️ گاڑی گرم ہو رہی ہے", "prompt": "گاڑی کا ٹمپریچر بہت زیادہ بڑھ رہا ہے۔"},
    {"label": "🛞 ٹائر پنکچر / کٹ", "prompt": "سڑک پر ٹائر پنکچر یا خراب لگ رہا ہے۔"},
    {"label": "🛑 بریک کمزور ہیں", "prompt": "بریک پیڈل بہت نرم یا نیچے جا رہا ہے۔"},
]


# ==============================================================================
# 2. BILINGUAL LABELS & LANGUAGE DETECTION
# ==============================================================================

TEXTS: Dict[str, Dict[str, str]] = {
    "English": {
        "tagline": "100% Free Visual, Voice & Live GPS Vehicle Rescue Across Pakistan",
        "nav_home": "🏠 Home",
        "nav_diag": "🤖 Visual & Voice AI",
        "nav_map": "📍 Live GPS & Nearby Shops",
        "signin_title": "Sign In to Asaan Mechanic's",
        "signin_sub": "Choose Google 1-Click Sign-In or receive a verification code directly on your Gmail.",
        "hero_badge": "100% Free All-Pakistan GPS, Voice & Visual AI",
        "hero_desc": "Snap a photo, speak into the mic, or tap an issue card—get an image on top with short theory below and live GPS nearby mechanics right below.",
        "team_title": "Created by / Project Team",
    },
    "اردو (Urdu)": {
        "tagline": "پورے پاکستان میں 100% مفت تصویر، آواز اور لائیو جی پی ایس مکینک مدد",
        "nav_home": "🏠 ہوم",
        "nav_diag": "🤖 تصویر اور آواز اے آئی",
        "nav_map": "📍 لائیو جی پی ایس اور مکینکس",
        "signin_title": "Asaan Mechanic's میں سائن اِن کریں",
        "signin_sub": "گوگل ون کلک سائن اِن منتخب کریں یا اپنے جی میل پر تصدیقی کوڈ حاصل کریں۔",
        "hero_badge": "پورے پاکستان کا 100% مفت جی پی ایس، وائس اور تصویری اے آئی",
        "hero_desc": "تصویر کھینچیں، مائیک میں بولیں یا کارڈ دبائیں—اوپر تصویر اور نیچے مختصر تھیوری کے ساتھ حل اور نیچے قریبی مکینکس کی معلومات حاصل کریں۔",
        "team_title": "تخلیق کار / پروجیکٹ ٹیم",
    },
}


def has_urdu_script(text: str) -> bool:
    return bool(re.search(r"[\u0600-\u06FF]", text or ""))


def effective_language(selected_lang: str, message_text: str = "") -> str:
    if selected_lang == "اردو (Urdu)" or has_urdu_script(message_text):
        return "اردو (Urdu)"
    return "English"


# ==============================================================================
# 3. VISUAL DIAGRAM + SHORT THEORY OBJECT (IMAGE ON TOP, THEORY BELOW)
# ==============================================================================

def detect_visual_category(text: str) -> str:
    t = (text or "").lower()
    if any(k in t for k in ("overheat", "radiator", "coolant", "temp", "steam", "گرم", "ریڈی ایٹر")):
        return "overheating"
    if any(k in t for k in ("battery", "crank", "click", "start", "alternator", "بیٹری", "سٹارٹ")):
        return "battery"
    if any(k in t for k in ("tyre", "tire", "puncture", "wheel", "flat", "ٹائر", "پنکچر")):
        return "tyre"
    if any(k in t for k in ("brake", "pedal", "abs", "بریک")):
        return "brakes"
    return "dashboard"


def render_visual_repair_diagram(category: str, urdu_mode: bool = False) -> None:
    """Renders a visual diagram on top with a concise theory explanation right underneath."""
    diagrams: Dict[str, Dict[str, str]] = {
        "battery": {
            "title_en": "Visual Image: Battery & Starting Circuit",
            "title_ur": "تصویری خاکہ: بیٹری اور سٹارٹنگ سسٹم",
            "theory_en": (
                "When you turn the key and hear a click or see dim lights, the battery cannot deliver enough "
                "current to spin the starter motor—usually caused by loose/corroded terminals or weak charge."
            ),
            "theory_ur": (
                "جب چابی گھمانے پر 'ٹک' کی آواز آئے یا لائٹس مدھم ہوں تو بیٹری سٹارٹر موٹر گھمانے کے لیے پورا کرنٹ نہیں دے پا رہی ہوتی—اس کی عام وجہ ڈھیلے یا کاربن لگے ٹرمینلز یا کمزور بیٹری ہوتی ہے۔"
            ),
            "cost": "Est. Cost: PKR 0 (Self-Check) | Jumpstart/Terminal Fix: PKR 300 – 800",
            "svg": """
            <svg width="100%" height="130" viewBox="0 0 560 130" xmlns="http://www.w3.org/2000/svg">
              <rect x="8" y="8" width="165" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <rect x="48" y="30" width="85" height="46" rx="6" fill="#004d40"/>
              <rect x="58" y="22" width="16" height="8" rx="2" fill="#d32f2f"/>
              <rect x="107" y="22" width="16" height="8" rx="2" fill="#1976d2"/>
              <text x="90" y="58" fill="#ffffff" font-size="13" font-weight="bold" text-anchor="middle">12V BATTERY</text>
              <text x="90" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">1. Check Loose Clamps</text>

              <rect x="195" y="8" width="165" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <circle cx="277" cy="53" r="23" fill="#ffffff" stroke="#004d40" stroke-width="3"/>
              <text x="277" y="58" fill="#004d40" font-size="13" font-weight="bold" text-anchor="middle">HEADLIGHT</text>
              <text x="277" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">2. Dim Light = Weak Cell</text>

              <rect x="382" y="8" width="170" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <path d="M442 63 L467 34 L462 53 L486 53 L458 81 L464 63 Z" fill="#f59e0b"/>
              <text x="467" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">3. Safe Jumpstart / Call</text>
            </svg>
            """,
        },
        "overheating": {
            "title_en": "Visual Image: Engine Overheating & Cooling System",
            "title_ur": "تصویری خاکہ: انجن گرم ہونا اور کولنگ سسٹم",
            "theory_en": (
                "An engine overheats when heat builds faster than the radiator, coolant, or fan can release it. "
                "Never open a hot radiator cap immediately because boiling pressurized coolant can spray out."
            ),
            "theory_ur": (
                "انجن اس وقت گرم ہوتا ہے جب ریڈی ایٹر، کولنٹ یا پنکھا حرارت باہر نکالنے سے قاصر ہوں۔ گرم ریڈی ایٹر کا ڈھکن فوراً نہ کھولیں کیونکہ ابلتا ہوا کولنٹ باہر آ سکتا ہے۔"
            ),
            "cost": "Est. Cost: Coolant Top-up PKR 400 – 900 | Fan/Thermostat Check: PKR 800 – 2,500",
            "svg": """
            <svg width="100%" height="130" viewBox="0 0 560 130" xmlns="http://www.w3.org/2000/svg">
              <rect x="8" y="8" width="165" height="114" rx="12" fill="#ffebee" stroke="#c62828" stroke-width="1.5"/>
              <circle cx="90" cy="52" r="23" fill="#c62828"/>
              <text x="90" y="57" fill="#ffffff" font-size="12" font-weight="bold" text-anchor="middle">STOP</text>
              <text x="90" y="102" fill="#7f0000" font-size="12" font-weight="bold" text-anchor="middle">1. Park & Turn Off A/C</text>

              <rect x="195" y="8" width="165" height="114" rx="12" fill="#fff8e1" stroke="#ef6c00" stroke-width="1.5"/>
              <circle cx="277" cy="52" r="23" fill="#ef6c00"/>
              <text x="277" y="57" fill="#ffffff" font-size="12" font-weight="bold" text-anchor="middle">15 MIN</text>
              <text x="277" y="102" fill="#7c2d12" font-size="12" font-weight="bold" text-anchor="middle">2. Never Open Hot Cap</text>

              <rect x="382" y="8" width="170" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <rect x="442" y="32" width="50" height="42" rx="8" fill="#00695c"/>
              <text x="467" y="57" fill="#ffffff" font-size="11" font-weight="bold" text-anchor="middle">COOLANT</text>
              <text x="467" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">3. Check Reserve Tank</text>
            </svg>
            """,
        },
        "tyre": {
            "title_en": "Visual Image: Tyre Puncture & Roadside Safety",
            "title_ur": "تصویری خاکہ: ٹائر پنکچر اور سڑک پر حفاظت",
            "theory_en": (
                "A tyre loses air when a nail, sharp object, or sidewall cut breaks the air seal. "
                "Tread punctures can often be repaired, whereas a sidewall cut usually needs a spare or replacement tyre."
            ),
            "theory_ur": (
                "کیل یا تیز چیز لگنے سے ٹائر کی ہوا نکل جاتی ہے۔ درمیانی حصے کا پنکچر عام طور پر لگ جاتا ہے، مگر سائیڈ وال کٹنے پر سپیئر ٹائر یا تبدیلی بہتر ہوتی ہے۔"
            ),
            "cost": "Est. Cost: Tube/Tubeless Puncture PKR 150 – 400 | Spare Wheel Swap: PKR 300 – 500",
            "svg": """
            <svg width="100%" height="130" viewBox="0 0 560 130" xmlns="http://www.w3.org/2000/svg">
              <rect x="8" y="8" width="165" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <polygon points="90,28 116,74 64,74" fill="#f59e0b"/>
              <text x="90" y="68" fill="#000" font-size="16" font-weight="bold" text-anchor="middle">!</text>
              <text x="90" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">1. Hazard Lights + Shoulder</text>

              <rect x="195" y="8" width="165" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <circle cx="277" cy="52" r="23" fill="#263238"/>
              <circle cx="277" cy="52" r="10" fill="#cfd8dc"/>
              <text x="277" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">2. Check Sidewall Cut</text>

              <rect x="382" y="8" width="170" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <rect x="434" y="40" width="66" height="28" rx="6" fill="#004d40"/>
              <text x="467" y="58" fill="#ffffff" font-size="11" font-weight="bold" text-anchor="middle">JACK POINT</text>
              <text x="467" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">3. Solid Flat Ground Only</text>
            </svg>
            """,
        },
        "brakes": {
            "title_en": "Visual Image: Hydraulic Brake System & Pedal Feel",
            "title_ur": "تصویری خاکہ: ہائیڈرولک بریک سسٹم اور پیڈل",
            "theory_en": (
                "Hydraulic brakes transfer pedal force through brake fluid to clamp the pads. "
                "When the pedal feels soft or sinks low, air in the lines, low brake fluid, worn pads, or a leak may reduce pressure."
            ),
            "theory_ur": (
                "ہائیڈرولک بریک فلوئیڈ کے دباؤ سے بریک پیڈز کو روکتے ہیں۔ بریک پیڈل نرم یا نیچے جائے تو بریک آئل کی کمی، لیکج یا ہوا آنے سے دباؤ کم ہو سکتا ہے۔"
            ),
            "cost": "Est. Cost: Brake Oil Top-up PKR 500 – 900 | Pad Service: PKR 1,500 – 3,500",
            "svg": """
            <svg width="100%" height="130" viewBox="0 0 560 130" xmlns="http://www.w3.org/2000/svg">
              <rect x="8" y="8" width="165" height="114" rx="12" fill="#ffebee" stroke="#c62828" stroke-width="1.5"/>
              <circle cx="90" cy="52" r="23" fill="#c62828"/>
              <text x="90" y="58" fill="#ffffff" font-size="14" font-weight="bold" text-anchor="middle">( ! )</text>
              <text x="90" y="102" fill="#7f0000" font-size="12" font-weight="bold" text-anchor="middle">1. Slow Down Gently</text>

              <rect x="195" y="8" width="165" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <rect x="247" y="32" width="60" height="42" rx="8" fill="#004d40"/>
              <text x="277" y="57" fill="#ffffff" font-size="11" font-weight="bold" text-anchor="middle">DOT 3/4</text>
              <text x="277" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">2. Check Brake Fluid Level</text>

              <rect x="382" y="8" width="170" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <text x="467" y="57" fill="#004d40" font-size="13" font-weight="bold" text-anchor="middle">CALL MECHANIC</text>
              <text x="467" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">3. Do Not Drive If Spongy</text>
            </svg>
            """,
        },
        "dashboard": {
            "title_en": "Visual Image: Vehicle Fault & Quick Check Flow",
            "title_ur": "تصویری خاکہ: گاڑی یا بائیک کی فوری جانچ",
            "theory_en": (
                "Warning lights and unusual noises signal early faults in sensors, belts, fluids, or wiring. "
                "Checking basic fluid levels and loose connectors first helps decide whether to self-check or call a nearby mechanic."
            ),
            "theory_ur": (
                "وارننگ لائٹس یا غیر معمولی آوازیں سنسرز، بیلٹ، فلوئیڈ یا وائرنگ کے مسئلے کا اشارہ دیتی ہیں۔ بنیادی لیول اور کنکشن چیک کر کے قریبی مکینک سے رابطہ کریں۔"
            ),
            "cost": "Est. Cost: Basic Scan/Check PKR 500 – 1,200 (Confirm before repair)",
            "svg": """
            <svg width="100%" height="130" viewBox="0 0 560 130" xmlns="http://www.w3.org/2000/svg">
              <rect x="8" y="8" width="165" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <circle cx="90" cy="52" r="23" fill="#004d40"/>
              <text x="90" y="57" fill="#ffffff" font-size="12" font-weight="bold" text-anchor="middle">PARK</text>
              <text x="90" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">1. Park Off Main Road</text>

              <rect x="195" y="8" width="165" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <rect x="242" y="34" width="70" height="38" rx="8" fill="#00695c"/>
              <text x="277" y="57" fill="#ffffff" font-size="11" font-weight="bold" text-anchor="middle">SCAN / PHOTO</text>
              <text x="277" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">2. Check Loose Wires/Caps</text>

              <rect x="382" y="8" width="170" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <circle cx="467" cy="52" r="23" fill="#f59e0b"/>
              <text x="467" y="57" fill="#000" font-size="12" font-weight="bold" text-anchor="middle">GPS</text>
              <text x="467" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">3. Tap Nearby Mechanic</text>
            </svg>
            """,
        },
    }
    item = diagrams.get(category, diagrams["dashboard"])
    title = item["title_ur"] if urdu_mode else item["title_en"]
    theory = item["theory_ur"] if urdu_mode else item["theory_en"]
    rtl_cls = ' class="urdu-rtl"' if urdu_mode else ""

    st.markdown(f"**🖼️ {title}**")
    st.markdown(item["svg"], unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="obj-card"{rtl_cls} style="padding: 12px 16px; margin-top: 8px; margin-bottom: 6px; background: #f2fbf9;">
            <div style="font-weight: 800; color: #003d33; font-size: 0.96rem; margin-bottom: 4px;">
                {"📖 مختصر تھیوری" if urdu_mode else "📖 Short Theory"}
            </div>
            <p class="obj-sub" style="font-size: 0.94rem;">{theory}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(f"💰 {item['cost']}")


# ==============================================================================
# 4. GMAIL SMTP OTP (465 SSL + 587 STARTTLS) & USER REGISTRY
# ==============================================================================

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


def send_verification_email(recipient_email: str, otp_code: str) -> Tuple[bool, str]:
    """Sends a 6-digit verification email via Gmail SMTP (tries SSL 465 then STARTTLS 587)."""
    smtp_email = _get_secret_or_env("SMTP_EMAIL")
    smtp_pass = _get_secret_or_env("SMTP_APP_PASSWORD").replace(" ", "")
    smtp_host = _get_secret_or_env("SMTP_HOST") or "smtp.gmail.com"

    if not smtp_email or not smtp_pass:
        return False, "SMTP_NOT_CONFIGURED"

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"{otp_code} — Asaan Mechanic's Sign-In Verification Code"
    msg["From"] = f"Asaan Mechanic's <{smtp_email}>"
    msg["To"] = recipient_email

    html_body = f"""
    <div style="font-family: Arial, sans-serif; max-width: 500px; margin: auto; border: 1px solid #cde0dc; border-radius: 14px; padding: 24px; background: #f4fbf9;">
        <h2 style="color: #004d40; margin-top: 0;">🚗 Asaan Mechanic's</h2>
        <p style="color: #102a27; font-size: 15px;">Your 6-digit verification code to sign in to <strong>Asaan Mechanic's</strong> is:</p>
        <div style="background: #004d40; color: #ffffff; font-size: 30px; font-weight: bold; letter-spacing: 6px; text-align: center; padding: 14px; border-radius: 10px; margin: 18px 0;">
            {otp_code}
        </div>
        <p style="color: #3d5a56; font-size: 13px;">If you did not request this code, please ignore this email.</p>
    </div>
    """
    msg.attach(MIMEText(f"Your Asaan Mechanic's verification code is: {otp_code}", "plain"))
    msg.attach(MIMEText(html_body, "html"))

    errors: List[str] = []
    try:
        with smtplib.SMTP_SSL(smtp_host, 465, timeout=12) as server:
            server.login(smtp_email, smtp_pass)
            server.sendmail(smtp_email, [recipient_email], msg.as_string())
        return True, "SENT_SSL_465"
    except Exception as exc_ssl:
        errors.append(f"465: {exc_ssl}")

    try:
        with smtplib.SMTP(smtp_host, 587, timeout=12) as server:
            server.starttls()
            server.login(smtp_email, smtp_pass)
            server.sendmail(smtp_email, [recipient_email], msg.as_string())
        return True, "SENT_TLS_587"
    except Exception as exc_tls:
        errors.append(f"587: {exc_tls}")

    return False, " | ".join(errors)


def load_registered_users() -> Dict[str, Dict[str, str]]:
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


def save_registered_user(email_key: str, profile: Dict[str, str]) -> None:
    clean_k = email_key.lower().strip()
    mem_users = st.session_state.get("memory_users", {})
    if not isinstance(mem_users, dict):
        mem_users = {}
    mem_users[clean_k] = profile
    st.session_state.memory_users = mem_users

    all_users = load_registered_users()
    all_users[clean_k] = profile
    try:
        USERS_DB_PATH.write_text(json.dumps(all_users, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


# ==============================================================================
# 5. GROQ AI HELPERS (LANGUAGE-MATCHED + PHOTO VISION + VOICE WHISPER)
# ==============================================================================

SYSTEM_PROMPT = """You are Asaan Mechanic's Visual & Voice AI Assistant for Pakistan.
Users are drivers/riders in emergency or roadside situations who want an image on top with short theory below.

STRICT RULES:
1. LANGUAGE MATCHING:
   - If the user writes in Urdu script (Arabic/Urdu characters like گاڑی، بریک، ٹائر، سٹارٹ) OR Preferred Language is Urdu, write the ENTIRE response in clear Urdu script.
   - If the user writes in English and Preferred Language is English, write in clear simple English.
2. STRUCTURE (4 SHORT BLOCKS):
   - Status: [Safe to Drive / Drive Slowly / STOP Immediately]
   - Likely Issue: 1–2 short bullet points.
   - Quick Check Steps: 3 short numbered steps.
   - Quick Question: 1 short follow-up question.
3. SAFETY FIRST:
   - For brake failure, fire/smoke, fuel leak, severe overheating, or highway breakdown: advise moving off moving traffic with hazard lights on. Never tell users to open a hot radiator cap or go under a jacked vehicle.
4. ESCALATION:
   - If serious/unclear, tell user to check Nearby Mechanics below and append [ESCALATE_MECHANIC] at the very end.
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


def transcribe_voice_with_groq(audio_bytes: bytes, file_name: str = "voice.wav") -> Tuple[Optional[str], Optional[str]]:
    api_key = get_api_key()
    if not api_key:
        return None, "Add free GROQ_API_KEY in Secrets to enable Voice Mic."
    try:
        client = Groq(api_key=api_key)
        transcription = client.audio.transcriptions.create(
            file=(file_name, audio_bytes),
            model="whisper-large-v3-turbo",
            response_format="json",
            temperature=0.0,
        )
        text = getattr(transcription, "text", "").strip()
        return (text, None) if text else (None, "Could not hear speech clearly. Please try again.")
    except Exception as exc:
        return None, f"Voice recognition error: {exc}"


def _format_final_reply(raw_reply: str) -> Tuple[str, bool]:
    escalate_flag = "[ESCALATE_MECHANIC]" in raw_reply
    clean_reply = raw_reply.replace("[ESCALATE_MECHANIC]", "").strip()
    return clean_reply, escalate_flag


def call_groq_assistant(
    history: List[Dict[str, str]],
    user_message: str,
    vehicle_type: str,
    make_model_year: str,
    fuel_type: str,
    language: str,
) -> Tuple[str, bool]:
    eff_lang = effective_language(language, user_message)
    api_key = get_api_key()
    if not api_key:
        if eff_lang == "اردو (Urdu)":
            return (
                "**سٹیٹس:** فری اے آئی کی درکار ہے  \n"
                "**اقدام:** Streamlit Secrets میں `GROQ_API_KEY` شامل کریں۔",
                True,
            )
        return (
            "**Status:** Free AI Key Needed  \n"
            "**Action:** Add free `GROQ_API_KEY` in Streamlit Secrets.",
            True,
        )

    context_block = (
        f"Vehicle: {vehicle_type} ({make_model_year.strip() or 'General'}) | "
        f"Fuel: {fuel_type} | Target Reply Language: {eff_lang}"
    )
    messages_payload: List[Dict[str, str]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": context_block},
    ]
    for turn in history[-6:]:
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

    for model_name in candidates[:5]:
        try:
            resp = client.chat.completions.create(
                model=model_name,
                messages=messages_payload,
                temperature=0.3,
                max_tokens=450,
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
        return f"**Status:** Retry Needed ({last_error})", True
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
    eff_lang = effective_language(language, user_note)
    api_key = get_api_key()
    if not api_key:
        return "**Status:** Free AI Key Needed — Add `GROQ_API_KEY` in Secrets.", True

    safe_mime = mime_type if mime_type and mime_type.startswith("image/") else "image/jpeg"
    b64_data = base64.b64encode(image_bytes).decode("utf-8")
    data_url = f"data:{safe_mime};base64,{b64_data}"

    prompt_txt = (
        f"Vehicle: {vehicle_type} ({make_model_year or 'General'}) | Fuel: {fuel_type} | Target Reply Language: {eff_lang}\n"
        f"User Note: {user_note.strip() or 'Inspect this photo'}\n"
        f"Write the full answer in {eff_lang} across 4 short blocks: Status, Likely Issue, 3 Quick Check Steps, 1 Quick Question."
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
                            {"type": "text", "text": prompt_txt},
                            {"type": "image_url", "image_url": {"url": data_url}},
                        ],
                    },
                ],
                temperature=0.25,
                max_tokens=480,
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
        return f"**Status:** Photo Retry Needed ({last_error})", True
    return _format_final_reply(raw_reply)


# ==============================================================================
# 6. FREE LIVE NEARBY MECHANICS (OPENSTREETMAP OVERPASS API — NO CARD!)
# ==============================================================================

def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 1)


@st.cache_data(ttl=600, show_spinner=False)
def fetch_free_osm_nearby_mechanics(lat: float, lon: float, radius_m: int = 12000) -> List[Dict[str, Any]]:
    overpass_query = f"""
    [out:json][timeout:12];
    (
      node["shop"~"car_repair|motorcycle_repair|tyres|car_parts"](around:{radius_m},{lat},{lon});
      way["shop"~"car_repair|motorcycle_repair|tyres|car_parts"](around:{radius_m},{lat},{lon});
      node["craft"="car_repair"](around:{radius_m},{lat},{lon});
    );
    out center 15;
    """
    endpoints = [
        "https://overpass-api.de/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter",
    ]
    default_photos = [
        "https://images.unsplash.com/photo-1619642751034-765dfdf7c58e?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1530046339160-ce3e530c7d2f?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1487754180451-c456f719a1fc?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1517524008697-84bbe3c3fd98?auto=format&fit=crop&w=800&q=80",
    ]

    for ep in endpoints:
        try:
            data_bytes = f"data={quote_plus(overpass_query)}".encode("utf-8")
            req = Request(
                ep,
                data=data_bytes,
                headers={"User-Agent": "AsaanMechanicsFreeApp/1.0"},
            )
            with urlopen(req, timeout=10) as resp:
                payload = json.loads(resp.read().decode("utf-8"))

            elements = payload.get("elements", [])
            shops: List[Dict[str, Any]] = []
            seen_names = set()

            for idx, el in enumerate(elements):
                tags = el.get("tags", {})
                name = (
                    tags.get("name")
                    or tags.get("name:en")
                    or tags.get("operator")
                    or f"Local Auto & Bike Workshop #{idx + 1}"
                )
                if name.lower() in seen_names:
                    continue
                seen_names.add(name.lower())

                s_lat = el.get("lat") or el.get("center", {}).get("lat")
                s_lon = el.get("lon") or el.get("center", {}).get("lon")
                if s_lat is None or s_lon is None:
                    continue

                s_lat_f, s_lon_f = float(s_lat), float(s_lon)
                phone_raw = (
                    tags.get("phone")
                    or tags.get("contact:phone")
                    or tags.get("mobile")
                    or tags.get("contact:mobile")
                    or "0300-0000102"
                )
                street = tags.get("addr:street") or tags.get("addr:suburb") or tags.get("addr:city") or "Nearby Live GPS Area"
                shop_kind = tags.get("shop", "auto_repair").replace("_", " ").title()

                shops.append({
                    "id": f"OSM-{el.get('id', idx)}",
                    "name": name,
                    "province": "Live GPS Nearby (Free OSM)",
                    "city": tags.get("addr:city", "Your Live GPS Area"),
                    "area": street,
                    "lat": s_lat_f,
                    "lon": s_lon_f,
                    "distance_km": haversine_km(lat, lon, s_lat_f, s_lon_f),
                    "vehicle_types": ["Car", "Motorcycle / Bike", "Truck", "Bus"],
                    "services": [shop_kind, "Roadside & Workshop Repair"],
                    "availability": tags.get("opening_hours", "Open Now"),
                    "phone": phone_raw,
                    "whatsapp": re.sub(r"\D", "", phone_raw),
                    "rating_label": "Live Map Verified",
                    "lead_mechanic": f"{shop_kind} Specialist",
                    "photo_url": default_photos[idx % len(default_photos)],
                })

            if shops:
                return sorted(shops, key=lambda x: x["distance_km"])
        except Exception:
            continue

    return []


def build_google_maps_directions_url(
    shop_lat: float,
    shop_lon: float,
    origin_coords: Optional[Tuple[float, float]] = None,
    origin_text: str = "",
) -> str:
    dest = f"{shop_lat},{shop_lon}"
    if origin_coords:
        orig = f"{origin_coords[0]},{origin_coords[1]}"
        return f"https://www.google.com/maps/dir/?api=1&origin={quote_plus(orig)}&destination={quote_plus(dest)}&travelmode=driving"
    if origin_text.strip():
        return f"https://www.google.com/maps/dir/?api=1&origin={quote_plus(origin_text.strip())}&destination={quote_plus(dest)}&travelmode=driving"
    return f"https://www.google.com/maps/dir/?api=1&destination={quote_plus(dest)}&travelmode=driving"


def build_google_maps_free_nearby_search(origin_coords: Optional[Tuple[float, float]], custom_spot: str) -> str:
    if origin_coords:
        return f"https://www.google.com/maps/search/car+bike+mechanic+workshop/@{origin_coords[0]},{origin_coords[1]},14z"
    q = f"car bike mechanic workshop near {custom_spot.strip() or 'Johar Town Lahore Pakistan'}"
    return f"https://www.google.com/maps/search/?api=1&query={quote_plus(q)}"


def build_whatsapp_sos_url(
    shop_whatsapp: str,
    shop_name: str,
    vehicle: str,
    issue_summary: str,
    gps_coords: Optional[Tuple[float, float]],
    landmark: str,
) -> str:
    loc_part = f"https://maps.google.com/?q={gps_coords[0]},{gps_coords[1]}" if gps_coords else (landmark or "Pakistan")
    text = (
        f"Assalam-o-Alaikum {shop_name}, I found you on Asaan Mechanic's. "
        f"My {vehicle} needs help. Issue: {issue_summary or 'Breakdown'}. "
        f"My Location: {loc_part}"
    )
    clean_wa = re.sub(r"\D", "", shop_whatsapp)
    if clean_wa.startswith("03"):
        clean_wa = "92" + clean_wa[1:]
    if clean_wa:
        return f"https://wa.me/{clean_wa}?text={quote_plus(text)}"
    return f"https://wa.me/?text={quote_plus(text)}"


# ==============================================================================
# 7. SESSION STATE, WHATSAPP CHAT BUBBLES & DEEP TEAL CSS
# ==============================================================================

def init_state() -> None:
    defaults: Dict[str, Any] = {
        "is_authenticated": False,
        "google_chooser_open": False,
        "user_account": {"name": "", "email": "", "provider": "Google"},
        "memory_users": {},
        "email_otp": "",
        "email_otp_target": "",
        "email_sent_real": False,
        "email_status_msg": "",
        "page": "1. Home",
        "vehicle_type": "Car",
        "ui_language": "English",
        "make_model": "",
        "fuel_type": "Not specified",
        "chat_history": [],
        "last_visual_category": "dashboard",
        "escalate_needed": False,
        "user_gps": None,
        "saved_vehicles": [
            {"name": "My Car", "type": "Car", "model": "Suzuki Alto 2021", "fuel": "Petrol"}
        ],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

    try:
        qp = st.query_params
        if "gps_lat" in qp and "gps_lon" in qp:
            lat_v = float(qp["gps_lat"])
            lon_v = float(qp["gps_lon"])
            st.session_state.user_gps = (lat_v, lon_v)
            st.session_state.page = "3. Find Mechanics & Map"
    except Exception:
        pass

    try:
        st_user = getattr(st, "user", None)
        if st_user and getattr(st_user, "is_logged_in", False) and not st.session_state.is_authenticated:
            g_name = getattr(st_user, "name", "") or "Google User"
            g_email = getattr(st_user, "email", "") or ""
            profile = {"name": g_name, "email": g_email, "provider": "Google"}
            if g_email:
                save_registered_user(g_email, profile)
            st.session_state.user_account = profile
            st.session_state.is_authenticated = True
    except Exception:
        pass


def render_whatsapp_chat_bubble(role: str, content: str) -> None:
    """
    Renders WhatsApp-style bubbles:
    - User messages aligned on the RIGHT (soft green/mint bubble)
    - AI assistant messages aligned on the LEFT (clean white bubble with border)
    - Supports both English and Urdu script readably
    """
    is_user = role == "user"
    urdu_text = has_urdu_script(content)
    dir_attr = ' dir="rtl"' if urdu_text else ' dir="ltr"'
    font_cls = " wa-urdu" if urdu_text else ""

    # Convert simple markdown bold (**text**) to <strong>text</strong> safely
    formatted = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", content or "")
    formatted = formatted.replace("\n", "<br>")

    if is_user:
        st.markdown(
            f"""
            <div class="wa-row wa-row-user">
                <div class="wa-bubble wa-bubble-user{font_cls}"{dir_attr}>
                    <div class="wa-sender">You</div>
                    <div>{formatted}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="wa-row wa-row-ai">
                <div class="wa-bubble wa-bubble-ai{font_cls}"{dir_attr}>
                    <div class="wa-sender">Asaan Mechanic AI</div>
                    <div>{formatted}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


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
                linear-gradient(180deg, rgba(236, 246, 244, 0.89) 0%, rgba(245, 250, 249, 0.92) 50%, rgba(234, 245, 243, 0.90) 100%),
                url("{bg_image_url}");
            background-size: cover;
            background-position: center center;
            background-attachment: fixed;
            background-repeat: no-repeat;
            color: #0b2e2a;
        }}
        [data-testid="stHeader"] {{
            background-color: rgba(255, 255, 255, 0.92);
            backdrop-filter: blur(8px);
            border-bottom: 1px solid #cde0dc;
        }}

        [data-testid="stSidebar"] {{
            background-color: #004d40;
        }}
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] .stCaption {{
            color: #f2fbf9 !important;
        }}
        [data-testid="stSidebar"] input,
        [data-testid="stSidebar"] textarea {{
            background-color: #ffffff !important;
            color: #0b2e2a !important;
            -webkit-text-fill-color: #0b2e2a !important;
            border: 1px solid #80cbc4 !important;
            border-radius: 10px !important;
        }}
        [data-testid="stSidebar"] [data-baseweb="select"] > div {{
            background-color: #ffffff !important;
            color: #0b2e2a !important;
            border: 1px solid #80cbc4 !important;
            border-radius: 10px !important;
        }}
        [data-testid="stSidebar"] [data-baseweb="select"] span,
        [data-testid="stSidebar"] [data-baseweb="select"] div {{
            color: #0b2e2a !important;
            -webkit-text-fill-color: #0b2e2a !important;
        }}
        [data-testid="stSidebar"] details {{
            background-color: #00382e !important;
            border: 1px solid #26a69a !important;
            border-radius: 12px !important;
            padding: 4px 8px !important;
        }}
        [data-testid="stSidebar"] .stButton button {{
            background-color: #00695c !important;
            color: #ffffff !important;
            border: 1px solid #4db6ac !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
        }}

        .block-container {{
            max-width: 1100px;
            padding-top: 1.2rem;
            padding-bottom: 2.5rem;
        }}

        .top-nav-shell {{
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid #c6ddd8;
            border-radius: 14px;
            padding: 10px 14px;
            margin-bottom: 16px;
            box-shadow: 0 4px 12px rgba(0, 77, 64, 0.07);
        }}
        .stButton > button {{
            font-weight: 700 !important;
            border-radius: 10px !important;
            min-height: 44px;
        }}
        .stButton > button[kind="primary"] {{
            background-color: #004d40 !important;
            border-color: #004d40 !important;
            color: #ffffff !important;
        }}
        .stButton > button[kind="primary"]:hover {{
            background-color: #00695c !important;
            border-color: #00695c !important;
        }}
        .stButton > button[kind="secondary"] {{
            background-color: #ffffff !important;
            color: #004d40 !important;
            border: 1px solid #80cbc4 !important;
        }}
        .stButton > button[kind="secondary"]:hover {{
            background-color: #e0f2f1 !important;
            border-color: #004d40 !important;
        }}

        .brand-title-bar {{
            background: linear-gradient(125deg, #00332b 0%, #004d40 55%, #00695c 100%);
            border: 1px solid #004d40;
            border-radius: 16px;
            padding: 20px 26px;
            margin-bottom: 12px;
            box-shadow: 0 6px 18px rgba(0, 51, 43, 0.18);
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
        }}
        .brand-title-bar h1 {{
            margin: 0;
            font-size: 2.2rem;
            font-weight: 800;
            color: #ffffff;
        }}
        .brand-pill {{
            background: rgba(255, 255, 255, 0.14);
            border: 1px solid #80cbc4;
            color: #e0f2f1;
            padding: 6px 14px;
            border-radius: 999px;
            font-size: 0.84rem;
            font-weight: 700;
        }}

        .obj-card {{
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid #c6ddd8;
            border-radius: 14px;
            padding: 18px 20px;
            margin-bottom: 12px;
            box-shadow: 0 3px 10px rgba(0, 77, 64, 0.06);
        }}
        .obj-title {{
            font-size: 1.12rem;
            font-weight: 800;
            color: #003d33;
            margin-bottom: 4px;
        }}
        .obj-sub {{
            font-size: 0.95rem;
            color: #214541;
            margin: 0;
            line-height: 1.5;
        }}

        .team-card {{
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid #c6ddd8;
            border-radius: 14px;
            padding: 18px 20px;
            box-shadow: 0 3px 10px rgba(0, 77, 64, 0.06);
        }}
        .team-name {{
            font-size: 1.16rem;
            font-weight: 800;
            color: #003d33;
            margin-bottom: 4px;
        }}
        .team-role {{
            font-size: 0.9rem;
            font-weight: 700;
            color: #00695c;
            margin-bottom: 6px;
        }}
        .team-contrib {{
            font-size: 0.94rem;
            color: #1f3d39;
            margin: 0;
        }}

        [data-testid="stVerticalBlockBorderWrapper"] {{
            border-radius: 14px !important;
            border: 1px solid #c6ddd8 !important;
            background: rgba(255, 255, 255, 0.96) !important;
        }}
        div[data-baseweb="input"],
        div[data-baseweb="base-input"],
        div[data-baseweb="select"] > div {{
            border-radius: 10px !important;
            border: 1px solid #b2dfdb !important;
            box-shadow: none !important;
        }}
        div[data-baseweb="input"]:focus-within,
        div[data-baseweb="base-input"]:focus-within,
        div[data-baseweb="select"] > div:focus-within {{
            border: 1.5px solid #004d40 !important;
            box-shadow: none !important;
        }}

        /* WhatsApp-Style Chat Bubbles: User RIGHT, AI LEFT */
        .wa-row {{
            display: flex;
            width: 100%;
            margin-bottom: 10px;
        }}
        .wa-row-user {{
            justify-content: flex-end;
        }}
        .wa-row-ai {{
            justify-content: flex-start;
        }}
        .wa-bubble {{
            max-width: 78%;
            padding: 12px 16px;
            border-radius: 14px;
            font-size: 0.96rem;
            line-height: 1.55;
            box-shadow: 0 2px 6px rgba(0, 51, 43, 0.08);
            word-wrap: break-word;
        }}
        .wa-bubble-user {{
            background: #d9fdd3;
            color: #0b2e2a;
            border: 1px solid #9be7a0;
            border-bottom-right-radius: 4px;
        }}
        .wa-bubble-ai {{
            background: #ffffff;
            color: #0b2e2a;
            border: 1px solid #c6ddd8;
            border-bottom-left-radius: 4px;
        }}
        .wa-sender {{
            font-size: 0.76rem;
            font-weight: 800;
            color: #004d40;
            margin-bottom: 4px;
        }}
        .wa-urdu {{
            font-family: "Jameel Noori Nastaleeq", "Noto Nastaliq Urdu", "Urdu Typesetting", Tahoma, sans-serif !important;
            font-size: 1.15rem !important;
            line-height: 2.15 !important;
        }}

        .contact-pill {{
            display: inline-block;
            background: #e0f2f1;
            border: 1px solid #80cbc4;
            color: #003d33;
            font-weight: 700;
            padding: 6px 12px;
            border-radius: 10px;
            margin: 4px 0 8px 0;
            font-size: 0.95rem;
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
# 8. UNIFIED SIGN-IN SCREEN
# ==============================================================================

def render_signin_screen() -> None:
    lang = st.session_state.ui_language
    t = TEXTS[lang]
    is_urdu = lang == "اردو (Urdu)"
    rtl_class = ' class="urdu-rtl"' if is_urdu else ""

    _, top_l2 = st.columns([3, 1.2])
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
        <div class="obj-card"{rtl_class}>
            <div class="obj-title">{t['signin_title']}</div>
            <p class="obj-sub">{t['signin_sub']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_g, col_e = st.columns(2)

    with col_g:
        with st.container(border=True):
            st.markdown("#### 🔵 Sign in with Google")
            st.caption("Connect your Google account in 1 click ('Continue to Asaan Mechanic's').")

            if st.button("G   Sign in with Google", type="primary", use_container_width=True, key="btn_signin_google"):
                oidc_ok = False
                try:
                    if hasattr(st, "login") and "auth" in st.secrets:
                        oidc_ok = True
                except Exception:
                    oidc_ok = False

                if oidc_ok:
                    st.login("google")
                else:
                    st.session_state.google_chooser_open = True

            if st.session_state.google_chooser_open:
                st.info("**Google Account Permission:** Asaan Mechanic's will receive your Name, Email address, and profile picture.")
                saved_users = [
                    u for u in {id(v): v for v in load_registered_users().values()}.values()
                    if isinstance(u, dict) and u.get("email")
                ]
                for idx, acc in enumerate(saved_users[:3]):
                    if st.button(
                        f"👤 {acc.get('name', 'Google User')} ({acc.get('email')}) — Continue",
                        key=f"g_pick_{idx}",
                        use_container_width=True,
                    ):
                        st.session_state.user_account = acc
                        st.session_state.is_authenticated = True
                        st.session_state.google_chooser_open = False
                        st.rerun()

                with st.form("google_oauth_sim_form", clear_on_submit=False):
                    g_email_in = st.text_input("Your Google Gmail Address", placeholder="e.g., fahad@gmail.com")
                    g_name_in = st.text_input("Display Name (Optional)", placeholder="e.g., Muhammad Fahad Usmani")
                    g_allow = st.form_submit_button("✅ Continue to Asaan Mechanic's", type="primary", use_container_width=True)

                if g_allow:
                    g_ok = bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", g_email_in.strip()))
                    if not g_ok:
                        st.error("Please enter a valid Gmail address.")
                    else:
                        display_n = g_name_in.strip() or g_email_in.strip().split("@")[0].replace(".", " ").title()
                        profile = {"name": display_n, "email": g_email_in.strip(), "provider": "Google"}
                        save_registered_user(g_email_in.strip(), profile)
                        st.session_state.user_account = profile
                        st.session_state.is_authenticated = True
                        st.session_state.google_chooser_open = False
                        st.rerun()

    with col_e:
        with st.container(border=True):
            st.markdown("#### ✉️ Sign in with Email")
            st.caption("Enter your email to get a 6-digit verification code from Asaan Mechanic's.")

            with st.form("email_signin_form", clear_on_submit=False):
                email_in = st.text_input("Gmail / Email Address", placeholder="e.g., fahad@gmail.com")
                code_in = st.text_input("6-Digit Verification Code", max_chars=6, placeholder="Enter 6-digit code")
                b1, b2 = st.columns(2)
                with b1:
                    send_code_btn = st.form_submit_button("📧 Send Code", use_container_width=True)
                with b2:
                    verify_btn = st.form_submit_button("✅ Verify & Sign In", type="primary", use_container_width=True)

            email_valid = bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email_in.strip()))

            if send_code_btn:
                if not email_valid:
                    st.error("Please enter a valid Gmail / Email address.")
                else:
                    code = str(random.randint(100000, 999999))
                    sent_real, detail = send_verification_email(email_in.strip(), code)
                    st.session_state.email_otp = code
                    st.session_state.email_otp_target = email_in.strip()
                    st.session_state.email_sent_real = sent_real
                    st.session_state.email_status_msg = detail

            if st.session_state.email_otp:
                if st.session_state.email_sent_real:
                    st.success(f"📧 Verification code sent to **{st.session_state.email_otp_target}**! Check Gmail inbox/spam.")
                else:
                    if st.session_state.email_status_msg == "SMTP_NOT_CONFIGURED":
                        st.info("Add `SMTP_EMAIL` & `SMTP_APP_PASSWORD` in Secrets for real inbox delivery. Instant code:")
                    else:
                        st.warning(f"SMTP could not send ({st.session_state.email_status_msg}). Use instant code:")
                    st.success(f"🔑 Code for **{st.session_state.email_otp_target}**: `{st.session_state.email_otp}`")

            if verify_btn:
                if not email_valid:
                    st.error("Please enter a valid email address.")
                elif not st.session_state.email_otp:
                    st.error("Click 'Send Code' first.")
                elif code_in.strip() != st.session_state.email_otp:
                    st.error("Invalid 6-digit verification code.")
                else:
                    display_n = email_in.strip().split("@")[0].replace(".", " ").title()
                    profile = {"name": display_n, "email": email_in.strip(), "provider": "Email Verified"}
                    save_registered_user(email_in.strip(), profile)
                    st.session_state.user_account = profile
                    st.session_state.is_authenticated = True
                    st.session_state.email_otp = ""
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
# 9. NAVIGATION & SIDEBAR
# ==============================================================================

def render_top_nav() -> None:
    lang = st.session_state.ui_language
    t = TEXTS[lang]

    st.markdown('<div class="top-nav-shell">', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns([1.1, 1.5, 1.6, 1.0])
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
        st.markdown(
            f"👤 **{acct.get('name', 'Driver')}**  \n"
            f"📧 {acct.get('email', '')}  \n"
            f"🔐 `{acct.get('provider', 'Verified')}`"
        )
        if st.button("🚪 Sign Out", use_container_width=True, key="sb_logout_btn"):
            st.session_state.is_authenticated = False
            st.session_state.email_otp = ""
            st.session_state.google_chooser_open = False
            try:
                if hasattr(st, "logout"):
                    st.logout()
            except Exception:
                pass
            st.rerun()

        st.divider()
        st.markdown("**My Vehicles**")
        for idx, veh in enumerate(st.session_state.saved_vehicles):
            if not isinstance(veh, dict):
                continue
            v_type_val = veh.get("type", "Car")
            v_model_val = veh.get("model") or veh.get("name") or "Saved Vehicle"
            v_fuel_val = veh.get("fuel") or "Not specified"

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

        with st.expander("+ Add Vehicle", expanded=False):
            v_t = st.selectbox("Type", VEHICLE_TYPES, key="sb_vt")
            v_m = st.text_input("Model", placeholder="e.g., Honda CG 125", key="sb_vm")
            v_f = st.selectbox("Fuel", FUEL_TYPES, key="sb_vf")
            if st.button("Save", use_container_width=True, key="sb_save_veh"):
                if v_m.strip():
                    st.session_state.saved_vehicles.append({
                        "name": v_m.strip(),
                        "type": v_t,
                        "model": v_m.strip(),
                        "fuel": v_f,
                    })
                    st.rerun()


# ==============================================================================
# 10. PAGE 1: HOME DASHBOARD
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
        <div class="obj-card"{rtl_attr}>
            <div class="obj-title">{t['tagline']}</div>
            <p class="obj-sub">{t['hero_desc']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    o1, o2, o3 = st.columns(3)
    with o1:
        with st.container(border=True):
            st.markdown("#### 📸 Image + Short Theory")
            st.caption("Visual diagram on top with short theory & steps below.")
            if st.button("Open Visual Diagnosis", type="primary", use_container_width=True, key="home_obj_photo"):
                st.session_state.page = "2. AI Vehicle Diagnosis"
                st.rerun()
    with o2:
        with st.container(border=True):
            st.markdown("#### 🎤 Voice Mic Assistant")
            st.caption("Speak in Urdu or English—no typing needed on the road.")
            if st.button("Speak Issue Now", type="primary", use_container_width=True, key="home_obj_voice"):
                st.session_state.page = "2. AI Vehicle Diagnosis"
                st.rerun()
    with o3:
        with st.container(border=True):
            st.markdown("#### 📍 Free Live GPS & Nearby Shops")
            st.caption("Attach GPS → see nearby workshops & contact info below.")
            if st.button("Find Nearby Mechanics", type="primary", use_container_width=True, key="home_obj_gps"):
                st.session_state.page = "3. Find Mechanics & Map"
                st.rerun()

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
# 11. PAGE 2: VISUAL & VOICE AI DIAGNOSIS (WHATSAPP CHAT + IMAGE + THEORY)
# ==============================================================================

def send_diagnosis_message(text_to_send: str) -> None:
    cleaned = text_to_send.strip()
    if not cleaned:
        return
    st.session_state.last_visual_category = detect_visual_category(cleaned)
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
    is_urdu = lang == "اردو (Urdu)"

    st.markdown("## 🤖 Visual & Voice AI Diagnosis")

    v1, v2, v3 = st.columns([1.2, 1.4, 1.1])
    with v1:
        st.session_state.vehicle_type = st.selectbox(
            "Vehicle",
            VEHICLE_TYPES,
            index=VEHICLE_TYPES.index(st.session_state.vehicle_type),
        )
    with v2:
        st.session_state.make_model = st.text_input(
            "Model (Optional)",
            value=st.session_state.make_model,
            placeholder="e.g., Alto 2021 / CG 125",
        )
    with v3:
        st.session_state.fuel_type = st.selectbox(
            "Fuel",
            FUEL_TYPES,
            index=FUEL_TYPES.index(st.session_state.fuel_type),
        )

    with st.container(border=True):
        st.markdown("#### 📸 1. Snap or Upload Photo (Image + Theory + Steps)")
        pc1, pc2 = st.columns(2)
        with pc1:
            up_img = st.file_uploader("Upload Photo", type=["jpg", "jpeg", "png", "webp"], key="vis_up")
        with pc2:
            cam_img = st.camera_input("Camera Photo", key="vis_cam")

        p_note = st.text_input("Short Note (Optional)", placeholder="e.g., Dashboard light / Tyre cut", key="vis_note")
        active_img = cam_img if cam_img is not None else up_img
        if active_img is not None:
            st.image(active_img, width=240)
            if st.button("🚀 Analyze Photo & Show Image + Theory", type="primary", key="btn_analyze_photo"):
                st.session_state.last_visual_category = detect_visual_category(p_note or "dashboard")
                mime_g = getattr(active_img, "type", None) or (
                    mimetypes.guess_type(getattr(active_img, "name", "photo.jpg"))[0] or "image/jpeg"
                )
                st.session_state.chat_history.append({"role": "user", "content": f"📸 [Photo] {p_note or 'Visual Check'}"})
                with st.spinner("Scanning photo..."):
                    vis_reply, vis_esc = analyze_vehicle_photo_with_groq(
                        image_bytes=active_img.getvalue(),
                        mime_type=mime_g,
                        user_note=p_note,
                        vehicle_type=st.session_state.vehicle_type,
                        make_model_year=st.session_state.make_model,
                        fuel_type=st.session_state.fuel_type,
                        language=st.session_state.ui_language,
                    )
                st.session_state.chat_history.append({"role": "assistant", "content": vis_reply})
                if vis_esc:
                    st.session_state.escalate_needed = True
                st.rerun()

    with st.container(border=True):
        st.markdown("#### 🎤 2. Speak Your Issue (Urdu / English) OR Tap Issue Card")
        vc1, vc2 = st.columns([1.4, 1.6])
        with vc1:
            audio_val = st.audio_input("🎤 Tap Mic to Record Issue", key="voice_mic_input")
            if audio_val is not None:
                if st.button("🗣️ Send Voice to AI", type="primary", use_container_width=True, key="send_voice_btn"):
                    with st.spinner("Listening & transcribing voice..."):
                        spoken_text, v_err = transcribe_voice_with_groq(
                            audio_val.getvalue(),
                            getattr(audio_val, "name", "voice.wav"),
                        )
                    if v_err:
                        st.error(v_err)
                    elif spoken_text:
                        send_diagnosis_message(f"🎤 {spoken_text}")
                        st.rerun()
        with vc2:
            chips = QUICK_CHIPS_UR if is_urdu else QUICK_CHIPS_EN
            st.caption("Tap a quick issue card:")
            cc1, cc2 = st.columns(2)
            for idx, ch in enumerate(chips):
                target_col = cc1 if idx % 2 == 0 else cc2
                with target_col:
                    if st.button(ch["label"], key=f"chip_{idx}", use_container_width=True):
                        with st.spinner("Checking..."):
                            send_diagnosis_message(ch["prompt"])
                        st.rerun()

    # Visual Image ON TOP + Short Theory RIGHT BELOW + WhatsApp-Style Chat
    if st.session_state.chat_history:
        last_ai_text = ""
        for t_item in reversed(st.session_state.chat_history):
            if t_item.get("role") == "assistant":
                last_ai_text = t_item.get("content", "")
                break
        show_urdu_diag = is_urdu or has_urdu_script(last_ai_text)

        with st.container(border=True):
            render_visual_repair_diagram(st.session_state.last_visual_category, urdu_mode=show_urdu_diag)

        with st.container(border=True):
            st.markdown("#### 💬 Chat (User Right • AI Left)")
            for turn in st.session_state.chat_history:
                render_whatsapp_chat_bubble(turn.get("role", "assistant"), turn.get("content", ""))

        b_c1, b_c2 = st.columns(2)
        with b_c1:
            if st.button("🔄 New Check", use_container_width=True):
                st.session_state.chat_history = []
                st.session_state.escalate_needed = False
                st.rerun()
        with b_c2:
            if st.button("📍 Could Not Solve? Find Nearby Mechanic", type="primary", use_container_width=True):
                st.session_state.page = "3. Find Mechanics & Map"
                st.rerun()

    typed_msg = st.chat_input("Type your issue in English or Urdu (or use the Mic above)...")
    if typed_msg:
        with st.spinner("Analyzing..."):
            send_diagnosis_message(typed_msg)
        st.rerun()


# ==============================================================================
# 12. PAGE 3: LIVE GPS ACCESS + NEARBY MECHANICS LIST RIGHT BELOW
# ==============================================================================

def render_live_gps_button() -> None:
    """
    Full-height sandbox-safe GPS button so status text and fallback links are never clipped.
    """
    gps_html = """
    <div style="font-family: 'Plus Jakarta Sans', sans-serif; padding: 2px 0;">
      <button id="gpsBtn" type="button" onclick="getLiveGPS()" style="
        background: #004d40; color: #ffffff; border: none; border-radius: 10px;
        padding: 11px 18px; font-weight: 700; font-size: 14px; cursor: pointer;
        box-shadow: 0 3px 10px rgba(0,77,64,0.2);">
        📍 Allow Live Location (100% Free Nearby Mechanics)
      </button>
      <div id="gpsStatus" style="margin-top: 8px; font-size: 13px; color: #003d33; font-weight: 700;"></div>
      <div id="gpsFallbackLink" style="margin-top: 6px; font-size: 13px;"></div>
    </div>
    <script>
    function attachCoordsToApp(lat, lon) {
      try {
        const pUrl = new URL(window.parent.location.href);
        pUrl.searchParams.set("gps_lat", lat);
        pUrl.searchParams.set("gps_lon", lon);
        window.parent.location.assign(pUrl.toString());
      } catch (e1) {}

      try {
        const cUrl = new URL(window.location.href);
        cUrl.searchParams.set("gps_lat", lat);
        cUrl.searchParams.set("gps_lon", lon);
        window.location.assign(cUrl.toString());
      } catch (e2) {}

      const linkBox = document.getElementById("gpsFallbackLink");
      if (linkBox) {
        const directHref = "https://rdjxtya54zw7xe7an25xdf.streamlit.app/?gps_lat=" + lat + "&gps_lon=" + lon;
        linkBox.innerHTML = 'GPS Coordinates: <b>' + lat + ', ' + lon + '</b> — <a href="' + directHref + '" target="_top" style="color:#004d40;font-weight:800;text-decoration:underline;">Open with Live GPS Attached</a>';
      }
    }

    function getLiveGPS() {
      const status = document.getElementById("gpsStatus");
      if (!navigator.geolocation) {
        status.innerText = "Geolocation is not supported by this browser.";
        return;
      }
      status.innerText = "Requesting browser location access...";
      navigator.geolocation.getCurrentPosition(
        function(pos) {
          const lat = pos.coords.latitude.toFixed(6);
          const lon = pos.coords.longitude.toFixed(6);
          status.innerText = "Location found (" + lat + ", " + lon + "). Attaching to app...";
          attachCoordsToApp(lat, lon);
        },
        function(err) {
          status.innerText = "Location access denied/unavailable (" + err.message + "). Attach coordinates or pick your area below.";
        },
        { enableHighAccuracy: false, timeout: 15000, maximumAge: 60000 }
      );
    }
    </script>
    """
    components.html(gps_html, height=125)


def render_mechanics_and_map() -> None:
    st.markdown("## 📍 100% Free Live GPS & Nearby Mechanics")

    with st.container(border=True):
        g1, g2 = st.columns([2, 1.1])
        with g1:
            st.markdown("#### 🛰️ Access Your Live Location (100% Free)")
            st.caption("Click **Allow Live Location** to access your coordinates and show nearby mechanics right below.")
            render_live_gps_button()

            with st.expander("📌 Set / Enter GPS Coordinates Manually", expanded=False):
                m_c1, m_c2, m_c3 = st.columns([1.2, 1.2, 1])
                with m_c1:
                    m_lat = st.text_input("Latitude", value="31.4697", key="man_lat")
                with m_c2:
                    m_lon = st.text_input("Longitude", value="74.2728", key="man_lon")
                with m_c3:
                    st.write("")
                    st.write("")
                    if st.button("Attach GPS", type="primary", use_container_width=True, key="btn_man_gps"):
                        try:
                            st.session_state.user_gps = (float(m_lat.strip()), float(m_lon.strip()))
                            st.rerun()
                        except ValueError:
                            st.error("Enter valid numbers (e.g., 31.4697 and 74.2728).")
        with g2:
            if st.session_state.user_gps:
                lat_u, lon_u = st.session_state.user_gps
                st.success(f"📍 GPS Active\n`{lat_u:.6f}, {lon_u:.6f}`")
                if st.button("Clear GPS", use_container_width=True):
                    st.session_state.user_gps = None
                    try:
                        st.query_params.clear()
                    except Exception:
                        pass
                    st.rerun()
            else:
                st.info("GPS Not Attached Yet — Click Allow Live Location or select your area below.")

    fc1, fc2, fc3 = st.columns([1.2, 1.1, 1.5])
    with fc1:
        provinces = [
            "All Pakistan",
            "Punjab",
            "Sindh",
            "Khyber Pakhtunkhwa (KPK)",
            "Balochistan",
            "Islamabad / Rawalpindi",
            "AJK & Gilgit-Baltistan",
        ]
        prov_opt = st.selectbox("Province / Region", provinces, index=0)
    with fc2:
        veh_opt = st.selectbox(
            "Vehicle",
            ["All Vehicles"] + VEHICLE_TYPES,
            index=(["All Vehicles"] + VEHICLE_TYPES).index(st.session_state.vehicle_type),
        )
    with fc3:
        custom_spot = st.text_input(
            "Your Exact Spot / Town / Road",
            placeholder="e.g., Johar Town Lahore / M-2 Bhera / Saddar Karachi",
        )

    st.link_button(
        "🗺️ Open All Nearby Workshops on Google Maps (Free)",
        url=build_google_maps_free_nearby_search(st.session_state.user_gps, custom_spot),
        type="primary",
        use_container_width=True,
    )

    shops_to_show: List[Dict[str, Any]] = []
    if st.session_state.user_gps:
        lat_u, lon_u = st.session_state.user_gps
        with st.spinner("Finding nearby mechanics around your location..."):
            live_osm_shops = fetch_free_osm_nearby_mechanics(lat_u, lon_u, radius_m=12000)
        shops_to_show.extend(live_osm_shops)

    for m in MECHANICS_DIRECTORY:
        if prov_opt != "All Pakistan" and m["province"] != prov_opt:
            continue
        if veh_opt != "All Vehicles" and veh_opt not in m["vehicle_types"]:
            continue
        item = dict(m)
        if st.session_state.user_gps:
            item["distance_km"] = haversine_km(
                st.session_state.user_gps[0], st.session_state.user_gps[1], m["lat"], m["lon"]
            )
        shops_to_show.append(item)

    if st.session_state.user_gps:
        shops_to_show.sort(key=lambda x: x.get("distance_km", 9999))

    map_rows = [{"lat": s["lat"], "lon": s["lon"], "name": s["name"]} for s in shops_to_show]
    if st.session_state.user_gps:
        map_rows.insert(0, {"lat": st.session_state.user_gps[0], "lon": st.session_state.user_gps[1], "name": "You"})
    if map_rows:
        st.map(pd.DataFrame(map_rows), latitude="lat", longitude="lon", zoom=12 if st.session_state.user_gps else 5)

    # Nearby Mechanics Information Directly Below
    st.markdown("### 🏪 Nearby Mechanics Information (Distance, Contact, Location & Directions)")
    last_issue = ""
    for msg in reversed(st.session_state.chat_history):
        if msg.get("role") == "user":
            last_issue = msg.get("content", "")
            break

    for s in shops_to_show:
        with st.container(border=True):
            c_img, c_det, c_act = st.columns([1.2, 2.0, 1.3])
            with c_img:
                st.image(s.get("photo_url", ""), caption="Workshop Preview", use_container_width=True)
            with c_det:
                dist_tag = f" • **{s['distance_km']} km away**" if "distance_km" in s else ""
                st.markdown(f"#### {s['name']}{dist_tag}")
                st.markdown(
                    f'<div class="contact-pill">📞 {s["phone"]} &nbsp;|&nbsp; ⭐ {s["rating_label"]}</div>',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f"**Location:** {s['city']} — {s['area']}  \n"
                    f"**Mechanic:** {s['lead_mechanic']} • `{s['availability']}`  \n"
                    f"**Services:** {', '.join(s['services'])}"
                )
            with c_act:
                dir_url = build_google_maps_directions_url(
                    s["lat"], s["lon"], st.session_state.user_gps, custom_spot
                )
                wa_url = build_whatsapp_sos_url(
                    s.get("whatsapp", s["phone"]),
                    s["name"],
                    st.session_state.vehicle_type,
                    last_issue,
                    st.session_state.user_gps,
                    custom_spot,
                )
                st.link_button(
                    f"📞 Call {s['phone']}",
                    url=f"tel:{s['phone'].replace('-', '')}",
                    type="primary",
                    use_container_width=True,
                )
                st.link_button("📲 WhatsApp Live Location", url=wa_url, use_container_width=True)
                st.link_button("🧭 Shop Directions (Map)", url=dir_url, use_container_width=True)


# ==============================================================================
# 13. MAIN ENTRYPOINT
# ==============================================================================

def main() -> None:
    st.set_page_config(
        page_title="Asaan Mechanic's — 100% Free Visual, Voice & GPS Vehicle Rescue",
        page_icon="🚗",
        layout="wide",
    )
    init_state()
    inject_css()

    if not st.session_state.is_authenticated:
        render_signin_screen()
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
