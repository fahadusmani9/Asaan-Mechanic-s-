"""
Asaan Mechanic's — Object-Oriented Visual, Voice & Live GPS Vehicle Rescue App
- Email OTP via HTTPS email APIs (Brevo or Resend); SMTP fallback for local hosts
- Reliable GPS capture via URL sync + Quick City/Area & Manual Coordinates + Nearby Mechanics below
- Professional Location Setup UI & Strict Radius Filtering for Nearby Shops
"""

import base64
from html import escape
import json
import logging
import math
import mimetypes
import os
import random
import re
import smtplib
import sqlite3
import secrets
import time
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.error import HTTPError
from urllib.parse import quote_plus
from urllib.request import Request, urlopen

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from groq import Groq

from desktop_ui import hero, inject_desktop_styles, section_header
from pakistan_places import search_places
from visual_guide import illustrated_steps, representative_vehicle
from account_auth import account_settings, close_managed_session, render_accounts, restore_managed_session, save_managed_vehicles

logger = logging.getLogger(__name__)

# Wrench-and-pin identity.
BRAND_MARK_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48" aria-hidden="true">
<rect x="1" y="1" width="46" height="46" rx="13" fill="#132b3c" stroke="#426577"/>
<path fill="#4ee0c2" d="M24 7a12 12 0 0 0-12 12c0 8 8.9 16.9 12 21 3.1-4.1 12-13 12-21A12 12 0 0 0 24 7Z"/>
<path fill="#172d3b" d="M29.9 14.1a5 5 0 0 0-6.2 6.1l-5.8 5.8a1.7 1.7 0 0 0 2.4 2.4l5.8-5.8a5 5 0 0 0 6.1-6.2l-2.8 2.8-2.3-2.3z"/>
<circle cx="37" cy="35" r="4" fill="#ffba65" stroke="#132b3c" stroke-width="2"/>
</svg>"""

# One decorative scene for account access and the signed-in dashboard.
ROADSIDE_SCENE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 570 300" aria-hidden="true" focusable="false">
<defs>
<linearGradient id="road-hills" x2="0" y2="1"><stop stop-color="#214855"/><stop offset="1" stop-color="#152f42"/></linearGradient>
<linearGradient id="road-car" x2="1" y2="1"><stop stop-color="#69e3ca"/><stop offset="1" stop-color="#208575"/></linearGradient>
</defs>
<circle cx="420" cy="86" r="66" fill="#f4b966" opacity=".13"/>
<path d="M0 204 105 126 157 164 254 74 332 151 418 103 570 189V287H0Z" fill="url(#road-hills)"/>
<path d="m78 189 35-25 44 20 97-73 62 55 102-35 113 58" fill="none" stroke="#49727d" stroke-opacity=".55" stroke-width="2"/>
<path d="M0 243C162 227 267 211 365 191c69-14 128-9 205-22v70c-79 17-135 12-204 22C237 280 142 290 0 300Z" fill="#0c1e2a"/>
<path d="M0 270c157-14 263-41 365-59 65-12 138-8 205-24" fill="none" stroke="#83a2ab" stroke-opacity=".45" stroke-width="3" stroke-dasharray="17 15"/>
<path d="M291 210c42-17 34-56 78-70 25-8 40 0 73-26" fill="none" stroke="#ffbf75" stroke-width="3" stroke-linecap="round" stroke-dasharray="3 7"/>
<g transform="translate(93 148)">
<path d="M14 48l12-14 13-23c4-6 10-10 17-10h62c8 0 14 4 18 10l15 22 19 8c7 3 10 7 10 13v17H4V57c0-5 4-8 10-9Z" fill="url(#road-car)" stroke="#9af2e1" stroke-width="2" stroke-linejoin="round"/>
<path d="m36 34 12-19q3-5 10-5h28v24Zm58 0V10h23q6 0 9 5l13 19Z" fill="#153444" stroke="#b4e6e3" stroke-width="1.7"/>
<path d="M10 51h19m130 0h15" stroke="#ffe1a2" stroke-width="4" stroke-linecap="round"/>
<path d="M81 45h11" stroke="#c1fff3" stroke-width="2" stroke-linecap="round"/>
<circle cx="40" cy="71" r="15" fill="#101e29" stroke="#7794a0" stroke-width="2"/><circle cx="40" cy="71" r="5" fill="#8eacb5"/>
<circle cx="144" cy="71" r="15" fill="#101e29" stroke="#7794a0" stroke-width="2"/><circle cx="144" cy="71" r="5" fill="#8eacb5"/>
</g>
<g transform="translate(51 206)">
<path d="M18 1 35 30H1Z" fill="#ffc77d" stroke="#ffe4b6" stroke-width="1.5" stroke-linejoin="round"/>
<path d="M18 11v8m0 5v1" stroke="#3e2a21" stroke-width="2.7" stroke-linecap="round"/>
</g>
<g transform="translate(455 139)">
<path d="M0 12 14 1h58l13 11v42H0Z" fill="#28515a" stroke="#80b9ba" stroke-width="2"/>
<path d="M14 54V24h56v30M17 31h49m-49 8h49m-49 8h49" stroke="#94b9b7" stroke-width="2" fill="none"/>
</g>
<g transform="translate(413 29)">
<path d="M37 1a33 33 0 0 0-33 33c0 19 17 37 33 55 16-18 33-36 33-55A33 33 0 0 0 37 1Z" fill="#ffbf75" stroke="#ffe1b0" stroke-width="2"/>
<circle cx="37" cy="34" r="20" fill="#172f40"/>
<path d="M44 23a8 8 0 0 0-10 10l-9 9a3 3 0 0 0 4 4l9-9a8 8 0 0 0 10-10l-4 4-4-4Z" fill="#76e8cf"/>
</g>
</svg>"""


def render_roadside_hero(kicker: str, body: str, *, rtl: bool = False) -> None:
    st.markdown(
        f'<section class="am-hero am-roadside-hero" dir="{"rtl" if rtl else "ltr"}">'
        f'<div class="am-hero-copy"><span class="am-hero-kicker">{escape(kicker)}</span>'
        f'<h1>Asaan Mechanic&#39;s</h1><p>{escape(body)}</p></div>'
        f'<div class="am-roadside-art" aria-hidden="true">{ROADSIDE_SCENE}</div></section>',
        unsafe_allow_html=True,
    )


# ==============================================================================
# 1. TEAM CREDITS, QUICK AREAS & WORKSHOPS
# ==============================================================================

PROJECT_CREDIT = "Muhammad Fahad Usmani"

QUICK_AREAS_PK: Dict[str, Tuple[float, float, str]] = {
    "Select Quick Area...": (0.0, 0.0, ""),
    "Gujranwala (Rahwali / Chand Da Qila)": (32.1877, 74.1945, "Gujranwala, Punjab"),
    "Johar Town, Lahore": (31.4697, 74.2728, "Johar Town, Lahore"),
    "Model Town / Kalma Chowk, Lahore": (31.4826, 74.3239, "Model Town, Lahore"),
    "Gulberg / Liberty, Lahore": (31.5102, 74.3441, "Gulberg, Lahore"),
    "Shahdara / GT Road, Lahore": (31.6224, 74.2856, "Shahdara GT Road, Lahore"),
    "Islamabad (Blue Area / F-8)": (33.7138, 73.0625, "Islamabad"),
    "Karachi (Shahrah-e-Faisal)": (24.8607, 67.0642, "Karachi"),
    "Faisalabad (Sargodha Road)": (31.4504, 73.1350, "Faisalabad"),
    "Multan (Vehari Chowk / N-5)": (30.1575, 71.5249, "Multan"),
}

VEHICLE_TYPES = ["Car", "Motorcycle / Bike", "Truck", "Bus"]

VEHICLE_ICONS = {
    "Car": "🚗",
    "Motorcycle / Bike": "🏍️",
    "Truck": "🚛",
    "Bus": "🚌",
}

UI_LANGUAGES = ["English", "Roman Urdu", "اردو (Urdu)"]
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

USERS_DB_PATH = Path(os.environ.get("ASAN_MECHANICS_DB", "asaan_mechanics.db"))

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
        "phone": "",
        "whatsapp": "",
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
        "phone": "",
        "whatsapp": "",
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
        "phone": "",
        "whatsapp": "",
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
        "phone": "",
        "whatsapp": "",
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
        "phone": "",
        "whatsapp": "",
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
        "phone": "",
        "whatsapp": "",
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
        "phone": "",
        "whatsapp": "",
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
        "phone": "",
        "whatsapp": "",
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
        "phone": "",
        "whatsapp": "",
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
        "phone": "",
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
        "phone": "",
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

QUICK_CHIPS_ROMAN = [
    {"label": "🔋 Start Nahi Ho Rahi", "prompt": "Gari ya bike start nahi ho rahi aur tik ki awaz aati hai."},
    {"label": "🌡️ Gari Garam Ho Rahi", "prompt": "Gari ka temperature barh raha hai / overheat ho rahi hai."},
    {"label": "🛞 Tyre Puncture / Cut", "prompt": "Road par tyre puncture ya kharab lag raha hai."},
    {"label": "🛑 Brake Soft Hai", "prompt": "Brake pedal bohat soft ya neeche ja raha hai."},
]

QUICK_CHIPS_UR = [
    {"label": "🔋 سٹارٹ نہیں ہو رہی", "prompt": "گاڑی یا بائیک سٹارٹ نہیں ہو رہی اور ٹک کی آواز آتی ہے۔"},
    {"label": "🌡️ گاڑی گرم ہو رہی ہے", "prompt": "گاڑی کا ٹمپریچر بہت زیادہ بڑھ رہا ہے۔"},
    {"label": "🛞 ٹائر پنکچر / کٹ", "prompt": "سڑک پر ٹائر پنکچر یا خراب لگ رہا ہے۔"},
    {"label": "🛑 بریک کمزور ہیں", "prompt": "بریک پیڈل بہت نرم یا نیچے جا رہا ہے۔"},
]


# ==============================================================================
# 2. BILINGUAL + ROMAN URDU LABELS & AUTO LANGUAGE DETECTION
# ==============================================================================

TEXTS: Dict[str, Dict[str, str]] = {
    "English": {
        "tagline": "100% Free Visual, Voice & Live GPS Vehicle Rescue Across Pakistan",
        "nav_home": "Home",
        "nav_diag": "Check a breakdown",
        "nav_map": "Find a workshop",
        "signin_title": "Sign In to Asaan Mechanic's",
        "signin_sub": "Choose Google 1-Click Sign-In or receive your 6-digit verification code in your Gmail inbox.",
        "hero_badge": "Roadside help in Pakistan",
        "hero_desc": "Get guidance on a breakdown and find nearby workshops. Use a photo, voice note or text in English, Roman Urdu or Urdu.",
        "team_title": "Created by / Project Team",
    },
    "Roman Urdu": {
        "tagline": "Poore Pakistan mein 100% Free Tasveer, Voice aur Live GPS Mechanic Madad",
        "nav_home": "Home",
        "nav_diag": "Gaari ka masla check karein",
        "nav_map": "Workshop dhoondein",
        "signin_title": "Asaan Mechanic's mein Sign In karein",
        "signin_sub": "Google se 1-click sign in karein ya apne Gmail inbox mein 6-digit code mangwayein.",
        "hero_badge": "Pakistan mein roadside madad",
        "hero_desc": "Gaari ka masla batayein aur qareebi workshop dhoondein. Photo, voice note ya text bhejein.",
        "team_title": "Created by / Project Team",
    },
    "اردو (Urdu)": {
        "tagline": "پورے پاکستان میں 100% مفت تصویر، آواز اور لائیو جی پی ایس مکینک مدد",
        "nav_home": "ہوم",
        "nav_diag": "گاڑی کا مسئلہ چیک کریں",
        "nav_map": "ورکشاپ تلاش کریں",
        "signin_title": "Asaan Mechanic's میں سائن اِن کریں",
        "signin_sub": "گوگل ون کلک سائن اِن منتخب کریں یا اپنے جی میل ان باکس میں 6 ہندسوں کا کوڈ حاصل کریں۔",
        "hero_badge": "پاکستان میں سڑک پر گاڑی کی مدد",
        "hero_desc": "گاڑی کا مسئلہ بتائیں اور قریبی ورکشاپ تلاش کریں۔ تصویر، آواز یا تحریر استعمال کریں۔",
        "team_title": "تخلیق کار / پروجیکٹ ٹیم",
    },
}

ROMAN_URDU_WORDS = {
    "gari", "gaari", "batao", "kyun", "kya", "hai", "hain", "nhi", "nahi",
    "garam", "ho", "rahi", "raha",
    "awaz", "aa", "rhi", "rha", "pani", "kaam",
    "masla", "mushkil", "neeche", "upar", "aasan", "bhasha", "zaban",
}


def has_urdu_script(text: str) -> bool:
    return bool(re.search(r"[\u0600-\u06FF]", text or ""))


def has_roman_urdu(text: str) -> bool:
    words = re.findall(r"[a-zA-Z']+", (text or "").lower())
    if not words:
        return False
    matches = sum(1 for w in words if w in ROMAN_URDU_WORDS)
    return matches >= 2 or (len(words) <= 3 and matches >= 1)


def detect_reply_language(selected_lang: str, message_text: str) -> str:
    if has_urdu_script(message_text):
        return "اردو (Urdu)"
    if has_roman_urdu(message_text):
        return "Roman Urdu"
    if re.search(r"[a-zA-Z]{3,}", message_text or "") and selected_lang == "English":
        return "English"
    return selected_lang


# ==============================================================================
# 3. VISUAL DIAGRAM + SHORT THEORY OBJECT (IMAGE ON TOP, THEORY BELOW)
# ==============================================================================

def detect_visual_category(text: str) -> str:
    t = (text or "").lower()
    if any(k in t for k in ("overheat", "radiator", "coolant", "temp", "steam", "garam", "گرم", "ریڈی ایٹر")):
        return "overheating"
    if any(k in t for k in ("battery", "crank", "click", "start", "alternator", "بیٹری", "سٹارٹ")):
        return "battery"
    if any(k in t for k in ("tyre", "tire", "puncture", "wheel", "flat", "ٹائر", "پنکچر")):
        return "tyre"
    if any(k in t for k in ("brake", "break", "pedal", "abs", "بریک")):
        return "brakes"
    return "dashboard"


def render_visual_repair_diagram(category: str, lang_mode: str = "English") -> None:
    """Renders a visual diagram on top with a simple theory explanation right underneath."""
    diagrams: Dict[str, Dict[str, str]] = {
        "battery": {
            "title_en": "Visual Image: Battery & Starting Check",
            "title_ru": "Visual Image: Battery & Start Check (Asan Guide)",
            "title_ur": "تصویری خاکہ: بیٹری اور سٹارٹ چیک",
            "theory_en": (
                "A click or dim lights can point to low battery charge or a poor connection, but they do not confirm a battery fault. "
                "A mechanic can check the battery, connections and starter circuit before replacing parts."
            ),
            "theory_ru": (
                "Click ki awaaz ya dim lights weak battery ya connection ka ishara ho sakti hain, lekin fault confirm nahi hota. "
                "Mechanic battery, connections aur starter test kar ke wajah check kar sakta hai."
            ),
            "theory_ur": (
                "چابی گھمانے پر آواز یا مدھم لائٹس کمزور بیٹری یا کنکشن کی طرف اشارہ کر سکتی ہیں، مگر خرابی کی تصدیق نہیں ہوتیں۔ مکینک بیٹری، کنکشن اور سٹارٹر ٹیسٹ کر سکتا ہے۔"
            ),
            "cost": "Est. Cost: PKR 0 (Self-Check) | Jumpstart/Terminal Fix: PKR 300 – 800",
            "svg": """
            <svg width="100%" height="130" viewBox="0 0 560 130" xmlns="http://www.w3.org/2000/svg">
              <rect x="8" y="8" width="165" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <rect x="48" y="30" width="85" height="46" rx="6" fill="#004d40"/>
              <rect x="58" y="22" width="16" height="8" rx="2" fill="#d32f2f"/>
              <rect x="107" y="22" width="16" height="8" rx="2" fill="#1976d2"/>
              <text x="90" y="58" fill="#ffffff" font-size="13" font-weight="bold" text-anchor="middle">12V BATTERY</text>
              <text x="90" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">1. Check connections</text>

              <rect x="195" y="8" width="165" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <circle cx="277" cy="53" r="23" fill="#ffffff" stroke="#004d40" stroke-width="3"/>
              <text x="277" y="58" fill="#004d40" font-size="13" font-weight="bold" text-anchor="middle">HEADLIGHT</text>
              <text x="277" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">2. Dim lights are a clue</text>

              <rect x="382" y="8" width="170" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <path d="M442 63 L467 34 L462 53 L486 53 L458 81 L464 63 Z" fill="#f59e0b"/>
              <text x="467" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">3. Ask for a battery test</text>
            </svg>
            """,
        },
        "overheating": {
            "title_en": "Visual Image: Engine Overheating & Cooling",
            "title_ru": "Visual Image: Gari Garam Hona (Asan Guide)",
            "title_ur": "تصویری خاکہ: گاڑی گرم ہونا اور کولنگ",
            "theory_en": (
                "Simple Theory: Your engine makes heat while running, and the radiator, coolant, and fan push that heat out. "
                "When heat builds up too fast, the temperature rises. Never open a hot radiator cap right away because hot water/steam can spray out."
            ),
            "theory_ru": (
                "Asan Theory: Gari chalte waqt engine mein garmi banti hai aur radiator, coolant aur fan us garmi ko bahar nikalte hain. "
                "Agar coolant kam ho, leak ho, ya fan na chale to temperature barh jata hai. Garam radiator ka cap foran mat kholein, garam paani/bhap munh par aa sakti hai."
            ),
            "theory_ur": (
                "آسان تھیوری: گاڑی چلتے وقت انجن میں حرارت بنتی ہے اور ریڈی ایٹر، کولنٹ اور پنکھا اسے باہر نکالتے ہیں۔ کولنٹ کم ہو یا پنکھا نہ چلے تو ٹمپریچر بڑھ جاتا ہے۔ گرم ریڈی ایٹر کا ڈھکن فوراً نہ کھولیں۔"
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
              <rect x="442" y="32" width="50" height="42" rx="8" fill="#004d40"/>
              <text x="467" y="57" fill="#ffffff" font-size="11" font-weight="bold" text-anchor="middle">COOLANT</text>
              <text x="467" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">3. Check Reserve Tank</text>
            </svg>
            """,
        },
        "tyre": {
            "title_en": "Visual Image: Tyre Puncture & Road Safety",
            "title_ru": "Visual Image: Tyre Puncture (Asan Guide)",
            "title_ur": "تصویری خاکہ: ٹائر پنکچر اور حفاظت",
            "theory_en": (
                "Simple Theory: A nail, glass, or sharp stone can make a hole in the tyre so air escapes. "
                "A small hole in the middle tread can usually be repaired, but a cut on the side wall is risky and needs a spare or new tyre."
            ),
            "theory_ru": (
                "Asan Theory: Keel ya koi tez cheez lagne se tyre ki hawa nikal jati hai. "
                "Beech wale hisse mein chota puncture lag jata hai, lekin side wall (kinare) par cut ho to spare tyre lagana behtar hai."
            ),
            "theory_ur": (
                "آسان تھیوری: کیل یا تیز چیز لگنے سے ٹائر کی ہوا نکل جاتی ہے۔ درمیانی حصے کا پنکچر عام طور پر لگ جاتا ہے مگر سائیڈ کٹنے پر سپیئر ٹائر لگانا محفوظ ہوتا ہے۔"
            ),
            "cost": "Est. Cost: Tube/Tubeless Puncture PKR 150 – 400 | Spare Wheel Swap: PKR 300 – 500",
            "svg": """
            <svg width="100%" height="130" viewBox="0 0 560 130" xmlns="http://www.w3.org/2000/svg">
              <rect x="8" y="8" width="165" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <polygon points="90,28 116,74 64,74" fill="#f59e0b"/>
              <text x="90" y="68" fill="#000" font-size="16" font-weight="bold" text-anchor="middle">!</text>
              <text x="90" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">1. Hazard Lights + Side</text>

              <rect x="195" y="8" width="165" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <circle cx="277" cy="52" r="23" fill="#263238"/>
              <circle cx="277" cy="52" r="10" fill="#cfd8dc"/>
              <text x="277" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">2. Check Sidewall Cut</text>

              <rect x="382" y="8" width="170" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <rect x="434" y="40" width="66" height="28" rx="6" fill="#004d40"/>
              <text x="467" y="58" fill="#ffffff" font-size="11" font-weight="bold" text-anchor="middle">JACK POINT</text>
              <text x="467" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">3. Flat & Hard Ground</text>
            </svg>
            """,
        },
        "brakes": {
            "title_en": "Visual Image: Brake Pedal & Fluid Check",
            "title_ru": "Visual Image: Soft Brake (Asan Guide)",
            "title_ur": "تصویری خاکہ: بریک سسٹم اور پیڈل",
            "theory_en": (
                "Simple Theory: Pressing the brake pedal pushes brake fluid to stop the wheels. "
                "If the pedal feels soft or goes down too easily, brake fluid may be low, there may be air in the brake pipe, or brake pads/shoes may be worn."
            ),
            "theory_ru": (
                "Asan Theory: Jab aap brake dabate hain to brake oil ke pressure se wheels rukte hain. "
                "Agar pedal soft lage ya neeche jaye to brake oil kam ho sakta hai, pipe mein hawa aa sakti hai, ya brake pads/shoes ghis gaye hotay hain."
            ),
            "theory_ur": (
                "آسان تھیوری: بریک دبانے پر بریک آئل کے دباؤ سے پہیے رکتے ہیں۔ پیڈل نرم ہو یا نیچے جائے تو بریک آئل کی کمی، لیکج یا بریک پیڈز ختم ہونے کا خدشہ ہوتا ہے۔"
            ),
            "cost": "Est. Cost: Brake Oil Top-up PKR 500 – 900 | Pad Service: PKR 1,500 – 3,500",
            "svg": """
            <svg width="100%" height="130" viewBox="0 0 560 130" xmlns="http://www.w3.org/2000/svg">
              <rect x="8" y="8" width="165" height="114" rx="12" fill="#ffebee" stroke="#c62828" stroke-width="1.5"/>
              <circle cx="90" cy="52" r="23" fill="#c62828"/>
              <text x="90" y="58" fill="#ffffff" font-size="14" font-weight="bold" text-anchor="middle">( ! )</text>
              <text x="90" y="102" fill="#7f0000" font-size="12" font-weight="bold" text-anchor="middle">1. Slow Down & Stay Safe</text>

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
            "title_en": "Visual Image: Quick Vehicle Check",
            "title_ru": "Visual Image: Gari/Bike Quick Check",
            "title_ur": "تصویری خاکہ: فوری جانچ",
            "theory_en": (
                "Simple Theory: Warning lights or strange sounds are early signs that something needs attention, like oil, coolant, belts, or a sensor. "
                "Park safely first and check basic levels before driving far."
            ),
            "theory_ru": (
                "Asan Theory: Meter ki light ya ajeeb awaz is baat ka ishara hoti hai ke kisi cheez (jaise oil, pani/coolant, wire ya belt) mein masla hai. "
                "Pehle gari safe jagah rokein aur aasan cheezein check karein."
            ),
            "theory_ur": (
                "آسان تھیوری: میٹر کی وارننگ لائٹ یا غیر معمولی آواز کسی خرابی کا ابتدائی اشارہ ہوتی ہے۔ پہلے گاڑی محفوظ جگہ کھڑی کریں اور بنیادی چیزیں چیک کریں۔"
            ),
            "cost": "Est. Cost: Basic Scan/Check PKR 500 – 1,200 (Confirm before repair)",
            "svg": """
            <svg width="100%" height="130" viewBox="0 0 560 130" xmlns="http://www.w3.org/2000/svg">
              <rect x="8" y="8" width="165" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <circle cx="90" cy="52" r="23" fill="#004d40"/>
              <text x="90" y="57" fill="#ffffff" font-size="12" font-weight="bold" text-anchor="middle">PARK</text>
              <text x="90" y="102" fill="#003d33" font-size="12" font-weight="bold" text-anchor="middle">1. Park Off Main Road</text>

              <rect x="195" y="8" width="165" height="114" rx="12" fill="#e0f2f1" stroke="#00695c" stroke-width="1.5"/>
              <rect x="242" y="34" width="70" height="38" rx="8" fill="#004d40"/>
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
    if lang_mode == "اردو (Urdu)":
        title = item["title_ur"]
        theory = item["theory_ur"]
        rtl_cls = ' class="urdu-rtl"'
    elif lang_mode == "Roman Urdu":
        title = item["title_ru"]
        theory = item["theory_ru"]
        rtl_cls = ""
    else:
        title = item["title_en"]
        theory = item["theory_en"]
        rtl_cls = ""

    st.markdown(f"**🖼️ {title}**")
    st.markdown(item["svg"], unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="obj-card"{rtl_cls} style="padding: 12px 16px; margin-top: 8px; margin-bottom: 6px; background: #f2fbf9;">
            <div style="font-weight: 800; color: #003d33; font-size: 0.96rem; margin-bottom: 4px;">
                {"📖 مختصر تھیوری" if lang_mode == "اردو (Urdu)" else "📖 Short Theory"}
            </div>
            <p class="obj-sub" style="font-size: 0.94rem;">{theory}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption("For a current price, ask the workshop for a quote before approving work.")


# ==============================================================================
# 4. REAL GMAIL DELIVERY ONLY (RESEND HTTPS API -> GMAIL SMTP; NEVER ON SCREEN)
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
    """Send OTP through an HTTPS email API first; SMTP is only a last resort.

    Streamlit Cloud commonly blocks outbound SMTP. Configure either Brevo
    (recommended API option) or Resend in Streamlit Secrets.
    """
    html_body = f"""
    <div style="font-family: Arial, sans-serif; max-width: 500px; margin: auto; border: 1px solid #cde0dc; border-radius: 14px; padding: 24px; background: #f4fbf9;">
        <h2 style="color: #004d40; margin-top: 0;">🚗 Asaan Mechanic's</h2>
        <p style="color: #102a27; font-size: 15px;">Your 6-digit verification code for <strong>Asaan Mechanic's</strong> is:</p>
        <div style="background: #004d40; color: #ffffff; font-size: 30px; font-weight: bold; letter-spacing: 6px; text-align: center; padding: 14px; border-radius: 10px; margin: 18px 0;">
            {otp_code}
        </div>
        <p style="color: #3d5a56; font-size: 13px;">Enter this code on the sign-in page to continue. This code expires in 5 minutes.</p>
    </div>
    """
    plain_body = (
        f"Your Asaan Mechan ic's verification code is {otp_code}. "
        "It expires in 5 minutes. If you did not request this code, ignore this email."
    ).replace("Mechan ic's", "Mechanic's")

    # 1) Brevo HTTPS API (does not use SMTP ports)
    brevo_key = _get_secret_or_env("BREVO_API_KEY")
    brevo_from = _get_secret_or_env("BREVO_FROM_EMAIL")
    brevo_sender_name = _get_secret_or_env("BREVO_SENDER_NAME") or "Asaan Mechanic's"
    if brevo_key:
        if not brevo_from:
            return False, "BREVO_FROM_EMAIL is missing. Add the verified sender email from your Brevo account to Streamlit Secrets."
        try:
            payload = json.dumps({
                "sender": {"name": brevo_sender_name, "email": brevo_from},
                "to": [{"email": recipient_email}],
                "subject": "Asaan Mechanic's verification code",
                "htmlContent": html_body,
                "textContent": plain_body,
            }).encode("utf-8")
            req = Request(
                "https://api.brevo.com/v3/smtp/email",
                data=payload,
                headers={
                    "api-key": brevo_key,
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "User-Agent": "AsaanMechanics/1.0",
                },
                method="POST",
            )
            with urlopen(req, timeout=20) as resp:
                response_body = resp.read().decode("utf-8", errors="ignore")
                if 200 <= resp.status < 300:
                    return True, f"Verification code sent to {recipient_email}."
                return False, f"Brevo API returned HTTP {resp.status}: {response_body[:500]}"
        except HTTPError as http_err:
            detail = http_err.read().decode("utf-8", errors="ignore")
            return False, f"Brevo API error ({http_err.code}): {detail[:500]}"
        except Exception as exc:
            return False, f"Brevo connection error: {type(exc).__name__}: {exc}"

    # 2) Resend HTTPS API (requires a verified sending domain for arbitrary recipients)
    resend_key = _get_secret_or_env("RESEND_API_KEY")
    resend_from = _get_secret_or_env("RESEND_FROM") or "Asaan Mechanic's <onboarding@resend.dev>"
    if resend_key:
        try:
            payload = json.dumps({
                "from": resend_from,
                "to": [recipient_email],
                "subject": "Asaan Mechanic's verification code",
                "html": html_body,
                "text": plain_body,
            }).encode("utf-8")
            req = Request(
                "https://api.resend.com/emails",
                data=payload,
                headers={
                    "Authorization": f"Bearer {resend_key}",
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "User-Agent": "AsaanMechanics/1.0",
                },
                method="POST",
            )
            with urlopen(req, timeout=20) as resp:
                response_body = resp.read().decode("utf-8", errors="ignore")
                if 200 <= resp.status < 300:
                    return True, f"Verification code sent to {recipient_email}."
                return False, f"Resend API returned HTTP {resp.status}: {response_body[:500]}"
        except HTTPError as http_err:
            detail = http_err.read().decode("utf-8", errors="ignore")
            return False, f"Resend API error ({http_err.code}): {detail[:500]}"
        except Exception as exc:
            return False, f"Resend connection error: {type(exc).__name__}: {exc}"

    # 3) SMTP retained only for local hosts that permit outbound SMTP.
    smtp_email = _get_secret_or_env("SMTP_EMAIL")
    smtp_pass = _get_secret_or_env("SMTP_APP_PASSWORD").replace(" ", "")
    smtp_host = _get_secret_or_env("SMTP_HOST") or "smtp.gmail.com"
    if smtp_email and smtp_pass:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = "Asaan Mechanic's verification code"
        msg["From"] = f"Asaan Mechanic's <{smtp_email}>"
        msg["To"] = recipient_email
        msg.attach(MIMEText(plain_body, "plain"))
        msg.attach(MIMEText(html_body, "html"))
        errors = []
        for port, use_ssl in [(465, True), (587, False)]:
            try:
                if use_ssl:
                    with smtplib.SMTP_SSL(smtp_host, port, timeout=8) as server:
                        server.login(smtp_email, smtp_pass)
                        server.sendmail(smtp_email, [recipient_email], msg.as_string())
                else:
                    with smtplib.SMTP(smtp_host, port, timeout=8) as server:
                        server.starttls()
                        server.login(smtp_email, smtp_pass)
                        server.sendmail(smtp_email, [recipient_email], msg.as_string())
                return True, f"Verification code sent to {recipient_email}."
            except Exception as exc:
                errors.append(f"port {port}: {type(exc).__name__}")
        return False, "SMTP is blocked or unavailable on this host (" + ", ".join(errors) + "). Configure BREVO_API_KEY + BREVO_FROM_EMAIL, or RESEND_API_KEY + a verified sending domain."

    return False, (
        "Email OTP is not configured. Add BREVO_API_KEY and BREVO_FROM_EMAIL (verified sender) "
        "in Streamlit Secrets. Resend is also supported with RESEND_API_KEY and a verified sending domain."
    )


def load_registered_users() -> Dict[str, Dict[str, str]]:
    mem_users = st.session_state.get("memory_users", {})
    if not isinstance(mem_users, dict):
        mem_users = {}
    disk_users: Dict[str, Dict[str, str]] = {}
    try:
        _init_user_db()
        with sqlite3.connect(USERS_DB_PATH) as conn:
            rows = conn.execute("SELECT email, name, provider FROM users").fetchall()
        for email, name, provider in rows:
            disk_users[email.lower()] = {"email": email, "name": name, "provider": provider}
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
    try:
        _init_user_db()
        with sqlite3.connect(USERS_DB_PATH) as conn:
            conn.execute("""INSERT INTO users(email, name, provider) VALUES (?, ?, ?)
                ON CONFLICT(email) DO UPDATE SET name=excluded.name, provider=excluded.provider""",
                (clean_k, profile.get("name", "Driver"), profile.get("provider", "Verified")))
    except Exception as exc:
        st.warning(f"Could not persist user profile: {exc}")


# ==============================================================================
# 5. GROQ AI HELPERS (EASY WORDS + ENGLISH / ROMAN URDU / URDU MATCHING)
# ==============================================================================

SYSTEM_PROMPT = """You are Asaan Mechanic's friendly vehicle helper in Pakistan.
Explain things in VERY EASY, everyday words that any normal driver or bike rider can understand immediately. Avoid hard technical jargon.

STRICT LANGUAGE RULES:
1. If the user writes in Roman Urdu (like "gari garam ho rahi hai", "brake soft hai", "tyre puncture"), reply in EASY ROMAN URDU.
2. If the user writes in Urdu script (like "گاڑی گرم ہو رہی ہے"), reply in EASY URDU SCRIPT.
3. If the user writes in English, reply in EASY, SIMPLE ENGLISH.
4. Always use 4 short parts:
   - Status: [Stop Safely / Needs Inspection / Not Enough Information]. Never certify that a vehicle is safe to drive.
   - Likely Reason: 1–2 easy bullet points.
   - Easy Check Steps: 3 short steps.
   - Quick Question: 1 short question.
5. Do not invent repair prices, opening hours, or workshop details. Safety first: If brakes, overheating, fire/smoke, or fuel leak is mentioned, tell them to pull over safely with hazard lights on and never open a hot radiator cap.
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
        return None, "Voice checks are temporarily unavailable. You can still find a workshop."
    if not audio_bytes or len(audio_bytes) > 10_000_000:
        return None, "Record a shorter voice note (up to 10 MB) and try again."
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
        logger.warning("Voice transcription failed: %s", type(exc).__name__)
        return None, "Could not transcribe that recording. Type the issue or try a shorter recording."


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
    reply_lang = detect_reply_language(language, user_message)
    api_key = get_api_key()
    if not api_key:
        return "**Status:** AI checks are unavailable right now. You can still find a nearby workshop.", True

    context_block = (
        f"Vehicle: {vehicle_type} ({make_model_year.strip() or 'General'}) | "
        f"Fuel: {fuel_type} | Reply Language: {reply_lang}"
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
                temperature=0.35,
                max_tokens=420,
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
        logger.warning("Text diagnosis failed: %s", type(last_error).__name__)
        return "**Status:** Could not complete the check. Try again shortly, or find a nearby workshop.", True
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
    reply_lang = detect_reply_language(language, user_note)
    api_key = get_api_key()
    if not api_key:
        return "**Status:** Photo checks are unavailable right now. You can still find a nearby workshop.", True
    if not image_bytes or len(image_bytes) > 4_000_000:
        return "**Status:** Choose a photo smaller than 4 MB.", False

    safe_mime = mime_type if mime_type and mime_type.startswith("image/") else "image/jpeg"
    b64_data = base64.b64encode(image_bytes).decode("utf-8")
    data_url = f"data:{safe_mime};base64,{b64_data}"

    prompt_txt = (
        f"Vehicle: {vehicle_type} ({make_model_year or 'General'}) | Fuel: {fuel_type} | Reply Language: {reply_lang}\n"
        f"User Note: {user_note.strip() or 'Check this photo'}\n"
        f"Reply in EASY {reply_lang} with 4 short parts: Status, Likely Reason, 3 Easy Check Steps, 1 Quick Question."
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
        logger.warning("Photo diagnosis failed: %s", type(last_error).__name__)
        return "**Status:** Could not check that photo. Try a clearer image or describe the issue in text.", True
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
    a = min(1.0, max(0.0, a))
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


@st.cache_data(ttl=600, show_spinner=False)
def _fetch_live_osm_workshops(lat: float, lon: float, radius_m: int = 12000) -> List[Dict[str, Any]]:
    overpass_query = f"""
    [out:json][timeout:6];
    (
      nwr["shop"~"^(car_repair|motorcycle_repair|tyres)$"](around:{radius_m},{lat},{lon});
      nwr["craft"="car_repair"](around:{radius_m},{lat},{lon});
    );
    out center;
    """
    endpoints = [
        "https://overpass-api.de/api/interpreter",
        "https://overpass.private.coffee/api/interpreter",
    ]
    for i, ep in enumerate(endpoints):
        try:
            data_bytes = f"data={quote_plus(overpass_query)}".encode("utf-8")
            req = Request(
                ep if i == 0 else f"{ep}?{data_bytes.decode('ascii')}",
                data=data_bytes if i == 0 else None,
                headers={"User-Agent": "AsaanMechanicsFreeApp/1.0"},
            )
            with urlopen(req, timeout=4) as resp:
                payload = json.loads(resp.read(2_000_001).decode("utf-8"))

            elements = payload.get("elements")
            # Timeout/partial results are not the same as a successful empty lookup.
            if not isinstance(elements, list) or payload.get("remark"):
                logger.info("OpenStreetMap returned incomplete data from %s", ep)
                continue
            shops: List[Dict[str, Any]] = []
            seen_places = set()

            for idx, el in enumerate(elements):
                tags = el.get("tags", {})
                name = (
                    tags.get("name")
                    or tags.get("name:en")
                    or tags.get("operator")
                    or f"Unnamed map listing #{idx + 1}"
                )
                center = el.get("center") or {}
                try:
                    s_lat_f = float(el.get("lat", center.get("lat")))
                    s_lon_f = float(el.get("lon", center.get("lon")))
                except (TypeError, ValueError):
                    continue
                if not (-90 <= s_lat_f <= 90 and -180 <= s_lon_f <= 180):
                    continue
                # Keep similarly named branches at different locations.
                identity = (name.casefold(), round(s_lat_f, 4), round(s_lon_f, 4))
                if identity in seen_places:
                    continue
                seen_places.add(identity)
                phone_raw = (
                    tags.get("phone")
                    or tags.get("contact:phone")
                    or tags.get("mobile")
                    or tags.get("contact:mobile")
                    or ""
                )
                street = tags.get("addr:street") or tags.get("addr:suburb") or tags.get("addr:city") or ""
                shop_kind = {
                    "car_repair": "Car repair workshop",
                    "motorcycle_repair": "Motorcycle repair workshop",
                    "tyres": "Tyre shop",
                }.get(tags.get("shop") or tags.get("craft"), "Workshop")

                shops.append({
                    "id": f"OSM-{el.get('type', 'node')}-{el.get('id', idx)}",
                    "name": name,
                    "city": tags.get("addr:city", ""),
                    "area": street,
                    "lat": s_lat_f,
                    "lon": s_lon_f,
                    "distance_km": haversine_km(lat, lon, s_lat_f, s_lon_f),
                    "services": [shop_kind],
                    "availability": tags.get("opening_hours", "Hours not listed"),
                    "phone": phone_raw,
                    "whatsapp": re.sub(r"[^\d]", "", str(tags.get("contact:whatsapp") or tags.get("whatsapp") or "")),
                })

            return sorted(shops, key=lambda x: x["distance_km"])
        except Exception as exc:
            logger.info("OpenStreetMap request failed at %s (%s)", ep, type(exc).__name__)
            continue

    raise LookupError("The live workshop data service did not return complete results.")



def fetch_free_osm_nearby_mechanics(lat: float, lon: float, radius_m: int = 12000) -> Optional[List[Dict[str, Any]]]:
    try:
        return _fetch_live_osm_workshops(lat, lon, radius_m)
    except LookupError:
        # Do not cache failed lookups; the next explicit retry can query live data.
        return None


@st.cache_data(show_spinner=False)
def load_workshop_snapshot() -> Dict[str, Any]:
    path = Path(__file__).with_name("data") / "pakistan_workshops.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data.get("listings"), list) and data.get("date") else {}
    except (OSError, ValueError, AttributeError):
        return {}


def saved_workshops_near(lat: float, lon: float, radius_km: float) -> Tuple[str, List[Dict[str, Any]]]:
    snapshot = load_workshop_snapshot()
    categories = {"car_repair": "Car repair workshop", "motorcycle_repair": "Motorcycle repair workshop", "tyres": "Tyre shop"}
    results = []
    seen = set()
    for ident, name, kind, shop_lat, shop_lon, area in snapshot.get("listings", []):
        if abs(shop_lat - lat) > radius_km / 109 + 0.01:
            continue
        distance_km = haversine_km(lat, lon, shop_lat, shop_lon)
        if distance_km > radius_km:
            continue
        identity = (name.casefold() or kind, round(shop_lat, 4), round(shop_lon, 4))
        if identity in seen:
            continue
        seen.add(identity)
        category = categories[kind]
        results.append({
            "id": ident, "name": name or f"Unnamed {category.lower()}",
            "area": area, "lat": shop_lat, "lon": shop_lon,
            "distance_km": distance_km, "services": [category], "offline_osm": True,
        })
    return snapshot.get("date", ""), sorted(results, key=lambda item: item["distance_km"])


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
    q = f"car bike mechanic workshop near {custom_spot.strip() or 'me'}"
    return f"https://www.google.com/maps/search/?api=1&query={quote_plus(q)}"


def build_workshop_contact_message(
    shop_name: str,
    vehicle: str,
    *,
    issue_summary: str = "",
    search_coords: Optional[Tuple[float, float]] = None,
    search_label: str = "",
) -> str:
    lines = [
        f"Assalam-o-Alaikum {shop_name}, I found your listing on Asaan Mechanic's.",
        f"Can you help with my {vehicle}?",
    ]
    if issue_summary.strip():
        lines.append(f"Issue: {issue_summary.strip()}")
    if search_coords:
        lat, lon = search_coords
        label = search_label.strip()
        prefix = f"Search location ({label})" if label else "Search location"
        lines.append(f"{prefix}: https://maps.google.com/?q={lat},{lon}")
    return "\n".join(lines)


def build_whatsapp_draft_url(number: str, message: str) -> str:
    if not re.fullmatch(r"(?:03\d{9}|923\d{9})", number):
        raise ValueError("WhatsApp number is not listed in a supported format.")
    clean_number = "92" + number[1:] if number.startswith("03") else number
    return f"https://wa.me/{clean_number}?text={quote_plus(message)}"


def render_whatsapp_contact(
    shop: Dict[str, Any],
    number: str,
    vehicle: str,
    issue_summary: str,
    search_coords: Optional[Tuple[float, float]],
    search_label: str,
    key_prefix: str,
) -> None:
    with st.expander("Preview WhatsApp message"):
        st.caption("Choose what to include. Nothing is sent automatically.")
        share_location = st.checkbox(
            "Include my selected search location", disabled=search_coords is None,
            key=f"{key_prefix}_location",
        )
        share_issue = st.checkbox(
            "Include my last issue description", disabled=not issue_summary.strip(),
            key=f"{key_prefix}_issue",
        )
        message = build_workshop_contact_message(
            str(shop["name"]), vehicle,
            issue_summary=issue_summary if share_issue else "",
            search_coords=search_coords if share_location else None,
            search_label=search_label if share_location else "",
        )
        st.text(message)
        if st.button("Prepare WhatsApp link", key=f"{key_prefix}_prepare"):
            st.caption("Your selected details are included in the link. Review again in WhatsApp before sending.")
            st.link_button(
                "Open draft in WhatsApp", url=build_whatsapp_draft_url(number, message),
                use_container_width=True,
            )


# ==============================================================================
# 7. SESSION STATE, WHATSAPP CHAT BUBBLES & PROFESSIONAL CSS
# ==============================================================================

def parse_coordinates(lat: str, lon: str) -> Tuple[float, float]:
    point = (float(lat), float(lon))
    if not (-90 <= point[0] <= 90 and -180 <= point[1] <= 180):
        raise ValueError("Latitude must be −90 to 90 and longitude −180 to 180.")
    return point


def init_state() -> None:
    defaults: Dict[str, Any] = {
        "is_authenticated": False,
        "demo_mode": False,
        "diagnosis_entry": "text",
        "google_chooser_open": False,
        "user_account": {"name": "", "email": "", "provider": "Google"},
        "memory_users": {},
        "email_otp": "",
        "email_otp_target": "",
        "email_sent_real": False,
        "email_feedback": "",
        "email_otp_expires_at": 0.0,
        "email_otp_attempts": 0,
        "email_otp_last_sent_at": 0.0,
        "page": "1. Home",
        "vehicle_type": "Car",
        "ui_language": "English",
        "make_model": "",
        "fuel_type": "Not specified",
        "chat_history": [],
        "last_visual_category": "dashboard",
        "escalate_needed": False,
        "user_gps": None,
        "gps_label": "",
        "nearby_radius_km": 15.0,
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
            st.session_state.user_gps = parse_coordinates(qp["gps_lat"], qp["gps_lon"])
            st.session_state.gps_label = "Live Browser GPS"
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


def clean_diagnosis_text(content: Any) -> str:
    """Keep the wording, without raw Markdown marks in driver-facing answers."""
    text = str(content or "").replace("\r\n", "\n")
    text = re.sub(r"(?m)^[ \t]*(?:#{1,6}|>)[ \t]+", "", text)
    text = re.sub(r"(?m)^[ \t]*[-+*][ \t]+", "• ", text)
    text = re.sub(r"(?m)^[ \t]*(?:-{3,}|_{3,}|\*{3,})[ \t]*$", "", text)
    text = re.sub(r"\[([^]\n]+)\]\(https?://[^\s)]+\)", r"\1", text)
    text = re.sub(r"__([^_\n]+)__", r"\1", text)
    text = re.sub(r"(?<!\w)_([^_\n]+)_(?!\w)", r"\1", text)
    text = re.sub(r"\\(?=[*`])", "", text)
    return text.replace("*", "").replace("`", "").strip()


def render_whatsapp_chat_bubble(role: str, content: str) -> None:
    is_user = role == "user"
    urdu_text = has_urdu_script(content)
    dir_attr = ' dir="rtl"' if urdu_text else ' dir="ltr"'
    font_cls = " wa-urdu" if urdu_text else ""

    formatted = escape(clean_diagnosis_text(content)).replace("\n", "<br>")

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


@st.cache_data(show_spinner=False)
def workshop_wallpaper_layer() -> str:
    # Artem Podrez, Pexels: https://www.pexels.com/photo/8985667/
    # Source asset is bundled with the app, so browser requests stay first-party.
    path = Path(__file__).resolve().parent / "assets" / "workshop-background.webp"
    try:
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    except OSError:
        return "linear-gradient(#101d2c, #101d2c)"
    return f'url("data:image/webp;base64,{encoded}")'


def inject_css() -> None:
    wallpaper_layer = workshop_wallpaper_layer()
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Noto+Nastaliq+Urdu:wght@400;600;700&display=swap');

        html, body, [class*="css"], .stApp {{
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        }}

        [data-testid="stAppViewContainer"] {{
            background: radial-gradient(ellipse at top right, #dceddf, #f5f8f4 55%);
            color: #0b2e2a;
        }}
        [data-testid="stHeader"] {{
            background-color: rgba(255, 255, 255, 0.92);
            backdrop-filter: blur(8px);
            border-bottom: 1px solid #cde0dc;
        }}



        .stApp [class*="st-key-am_feature_"], .stApp [class*="st-key-desktop_action_"] {{
          --tile-bg:#132d32; --tile-ink:#e9fbf7; --tile-accent:#17624f; --tile-border:#427269;
          background:var(--tile-bg)!important; color:var(--tile-ink)!important;
          border:1px solid var(--tile-border)!important; border-radius:18px!important;
          padding:1.05rem!important; box-shadow:0 7px 21px rgba(12,47,42,.08);
        }}
        .stApp .st-key-desktop_action_0 {{
          --tile-bg:#412815; --tile-ink:#fff2d9; --tile-accent:#804706; --tile-border:#af7438;
          --tile-art:#ffd07d;
          border-top:5px solid var(--tile-art)!important;
        }}
        .stApp .st-key-desktop_action_1 {{
          --tile-bg:#182b50; --tile-ink:#edf5ff; --tile-accent:#34568e; --tile-border:#628eca;
          --tile-art:#a5c9ff;
          border-left:5px solid var(--tile-art)!important;
        }}
        .stApp .st-key-desktop_action_2 {{
          --tile-bg:#103b31; --tile-ink:#e8fff4; --tile-accent:#12614e; --tile-border:#479d81;
          --tile-art:#87f2c6;
          border-bottom:5px solid var(--tile-art)!important;
        }}
        .stApp .st-key-am_feature_vehicle,.stApp .st-key-am_feature_manual {{
          --tile-bg:#1b3447; --tile-ink:#edf7ff; --tile-accent:#36596b; --tile-border:#52778c;
        }}
        .stApp .st-key-am_feature_check_methods {{
          --tile-bg:#192d56; --tile-ink:#edf5ff; --tile-accent:#34568e; --tile-border:#628eca;
        }}
        .stApp .st-key-am_feature_check_results {{
          --tile-bg:#412815; --tile-ink:#fff2d9; --tile-accent:#804706; --tile-border:#af7438;
        }}
        .stApp .st-key-am_feature_gps {{
          --tile-bg:#382854; --tile-ink:#f9efff; --tile-accent:#62458b; --tile-border:#8e75bf;
        }}
        .stApp .st-key-am_feature_location_status {{
          --tile-bg:#402e19; --tile-ink:#fff4da; --tile-accent:#6f5017; --tile-border:#987342;
        }}
        .stApp .st-key-am_feature_map {{
          --tile-bg:#153840; --tile-ink:#e4f9fa; --tile-accent:#18606a; --tile-border:#528b94;
        }}
        [class*="st-key-desktop_action_"] h3 {{
          color:var(--tile-ink)!important;font-size:1.45rem!important;line-height:1.2!important;
        }}
        .am-object-note {{
          color:var(--tile-ink);font-size:1.03rem;font-weight:650;margin:.25rem 0 .6rem;line-height:1.45;
        }}
        .am-object-art {{
          height:82px;display:flex;align-items:center;color:var(--tile-art,#7cf2cb);
          border-bottom:1px solid var(--tile-border);padding-bottom:.45rem;margin-bottom:.45rem;
        }}
        .am-object-art svg {{display:block;width:min(100%,240px);height:100%;}}
        .stApp [class*="st-key-desktop_action_"] [data-testid="stButton"] > button {{
          color:#fff!important;-webkit-text-fill-color:#fff!important;
          background:var(--tile-accent,#175746)!important;
          border:1px solid var(--tile-accent,#175746)!important;
          min-height:2.85rem;padding:.5rem .65rem;
          font-size:1rem!important;font-weight:750;opacity:1!important;
        }}
        .stApp [class*="st-key-desktop_action_"] [data-testid="stButton"] > button * {{
          color:#fff!important;-webkit-text-fill-color:#fff!important;
          font-size:1rem!important;font-weight:750!important;opacity:1!important;
        }}
        .stApp [class*="st-key-desktop_action_"] [data-testid="stButton"] > button:hover {{filter:brightness(.86);}}
        .stApp .st-key-am_feature_check_methods [data-testid="stButton"] > button {{
          background:#233f6d!important;color:#f0f6ff!important;border-color:#7694c3!important;
          font-size:1rem!important;opacity:1;
        }}
        .stApp .st-key-am_feature_check_methods [data-testid="stButton"] > button * {{
          color:#f0f6ff!important;-webkit-text-fill-color:#f0f6ff!important;opacity:1;
        }}
        .stApp .st-key-am_feature_check_methods [data-testid="stButton"] > button:disabled {{
          background:#243653!important;border-style:dashed!important;cursor:not-allowed;
        }}
        .am-feature-heading {{display:flex;gap:.75rem;align-items:flex-start;margin:0 0 .4rem;}}
        .am-feature-step {{display:grid;place-items:center;flex:none;min-width:36px;height:36px;
          background:var(--tile-accent);color:#fff;border-radius:10px;font-size:.86rem;font-weight:800;}}
        .am-feature-heading h3 {{
          font-size:1.3rem!important;line-height:1.25!important;padding:0!important;margin:0!important;
          color:var(--tile-ink)!important;
        }}
        .am-feature-heading p {{font-size:1rem;line-height:1.4;color:var(--tile-ink);margin:.27rem 0 0;}}
        [class*="st-key-am_feature_"] [data-testid="stCaptionContainer"] p {{
          color:var(--tile-ink)!important;font-size:.97rem!important;line-height:1.45!important;
        }}
        [class*="st-key-am_feature_"] [data-testid="stWidgetLabel"] p {{
          color:var(--tile-ink)!important;font-size:.96rem!important;font-weight:650;
        }}
        [class*="st-key-am_feature_"] [data-testid="stForm"], [class*="st-key-am_feature_"] [data-testid="stExpander"] {{
          background:rgba(5,12,24,.23)!important;border:1px solid var(--tile-border)!important;border-radius:12px!important;
        }}
        .stApp .st-key-am_feature_check_methods button[role="tab"] {{
          background:#1c3154!important;color:#e6f2ff!important;min-height:2.7rem;
          padding:.4rem .7rem;border-radius:8px;font-size:1rem!important;font-weight:750;
        }}
        .stApp .st-key-am_feature_check_methods button[role="tab"] * {{
          color:#e6f2ff!important;-webkit-text-fill-color:#e6f2ff!important;
        }}
        .stApp .st-key-am_feature_check_methods button[role="tab"][aria-selected="true"] {{
          background:#34568e!important;color:#fff!important;
        }}
        .stApp .st-key-am_feature_check_methods button[role="tab"][aria-selected="true"] * {{
          color:#fff!important;-webkit-text-fill-color:#fff!important;
        }}
        /* Shared readability defaults; section titles, icons and photos keep their sizing. */
        .stApp [data-testid="stWidgetLabel"] p,
        .stApp [data-testid="stCheckbox"] p,
        .stApp [data-testid="stRadioOption"] p,
        .stApp [data-testid="stToggle"] p,
        .stApp [data-testid="stExpander"] summary p,
        .stApp [data-testid="stExpander"] summary [data-testid="stMarkdownContainer"],
        .stApp [data-testid="stTabs"] button[role="tab"] p {{
          font-size:1rem!important;line-height:1.42!important;
        }}
        .stApp [data-testid="stCaptionContainer"] p,
        .stApp [data-testid="stCaptionContainer"] li,
        .stApp [class*="st-key-am_feature_"] [data-testid="stCaptionContainer"] p {{
          font-size:.97rem!important;line-height:1.5!important;
        }}
        .stApp [data-testid="stMain"] [data-testid="stCaptionContainer"] p {{
          color:#e4edf5;
        }}
        .stApp [data-testid="stAlertContainer"] p,
        .stApp [data-testid="stAlert"] p {{
          font-size:1rem;line-height:1.5;
          overflow-wrap:anywhere;
        }}
        .stApp [data-testid="stTextInput"] input,
        .stApp [data-testid="stTextArea"] textarea,
        .stApp [data-testid="stSelectbox"] [data-baseweb="select"],
        .stApp [data-testid="stSelectbox"] [role="combobox"],
        .stApp [data-baseweb="popover"] [role="option"],
        .stApp [data-baseweb="popover"] [role="option"] p,
        .stApp [data-testid="stButton"] button p,
        .stApp [data-testid="stFormSubmitButton"] button p,
        .stApp [data-testid="stLinkButton"] a p {{
          font-size:1rem;
        }}
        .stApp [data-testid="stFileUploaderDropzone"] span,
        .stApp [data-testid="stFileUploaderDropzone"] small {{
          font-size:.96rem;line-height:1.4;
        }}
        .stApp .am-home-hero .am-hero-kicker,
        .stApp .am-roadside-hero .am-hero-kicker,
        .stApp .am-page-head .am-hero-kicker,
        .stApp .am-credit-chip .am-credit-label,
        .stApp .am-location-chip .am-chip-radius {{
          font-size:.92rem;
        }}
        .stApp [data-testid="stSidebar"] .am-driver-region,
        .stApp [data-testid="stSidebar"] .am-profile-email,
        .stApp [data-testid="stSidebar"] .am-profile-title {{
          font-size:.98rem;
        }}
        .stApp [data-testid="stSidebar"] .am-driver-tools span,
        .stApp [data-testid="stSidebar"] .am-profile-status {{
          font-size:.92rem;line-height:1.38;
        }}

        /* Keep breakdown text easy to scan, even when the page needs scrolling. */
        .stApp .st-key-diagnosis_answer_format [data-testid="stWidgetLabel"] p {{
          font-size:clamp(1.12rem,1.45vw,1.23rem)!important;font-weight:800!important;
          line-height:1.28;color:#f4fbff!important;
        }}
        .stApp .st-key-diagnosis_answer_format [role="radiogroup"] {{
          gap:.6rem!important;flex-wrap:wrap;
        }}
        .stApp .st-key-diagnosis_answer_format [data-testid="stRadioOption"],
        .stApp .st-key-diagnosis_answer_format [data-baseweb="radio"] {{
          min-height:2.85rem;padding:.4rem .65rem;border:1px solid #68869a;
          border-radius:12px;background:#183246;color:#f4fbff;
        }}
        .stApp .st-key-diagnosis_answer_format [data-testid="stRadioOption"]:has(input:checked),
        .stApp .st-key-diagnosis_answer_format [data-testid="stRadioOption"][data-selected],
        .stApp .st-key-diagnosis_answer_format [data-baseweb="radio"]:has(input:checked) {{
          border-color:#87d8c5;background:#205049;
        }}
        .stApp .st-key-diagnosis_answer_format [data-testid="stRadioOption"] p,
        .stApp .st-key-diagnosis_answer_format [data-baseweb="radio"] p {{
          font-size:1.06rem!important;line-height:1.4;font-weight:700;color:#f4fbff!important;
        }}
        .stApp .st-key-am_breakdown_notice [data-testid="stAlertContainer"] p,
        .stApp .st-key-am_breakdown_notice [data-testid="stAlert"] p,
        .stApp .st-key-am_feature_guide_intro [data-testid="stAlert"] p {{
          font-size:1.06rem!important;line-height:1.56!important;
        }}
        .stApp .st-key-am_breakdown_notice [data-testid="stAlertContainer"],
        .stApp .st-key-am_breakdown_notice [data-testid="stAlert"] {{
          background:#493623!important;color:#fff4df!important;border:1px solid #b18a56;
          border-radius:12px;
        }}
        .stApp .st-key-am_breakdown_notice [data-testid="stAlert"] p {{
          color:#fff4df!important;
        }}
        .stApp .st-key-am_breakdown_privacy [data-testid="stExpander"] p {{
          font-size:1.05rem!important;line-height:1.5!important;
        }}
        .stApp [class*="st-key-am_feature_visual_step_"] .am-feature-heading h3 {{
          font-size:1.34rem!important;
        }}
        .stApp [class*="st-key-am_feature_visual_step_"] .am-feature-heading p {{
          font-size:1.06rem!important;line-height:1.55!important;
          overflow-wrap:anywhere;
        }}
        .stApp .st-key-am_guide_steps [data-testid="stHorizontalBlock"] {{
          align-items:flex-start;
        }}
        @media(max-width:680px) {{
          .stApp .st-key-am_guide_steps [data-testid="stHorizontalBlock"] {{
            flex-wrap:wrap!important;
          }}
          .stApp .st-key-am_guide_steps [data-testid="stColumn"] {{
            width:100%!important;flex:1 1 100%!important;min-width:0!important;
          }}
        }}
        .stApp .st-key-am_guide_explanation [data-testid="stText"],
        .stApp .st-key-am_guide_explanation [data-testid="stText"] p,
        .stApp .st-key-am_guide_explanation pre {{
          font-size:1.06rem!important;line-height:1.56!important;
          white-space:pre-wrap!important;overflow-wrap:anywhere;
        }}
        .stApp .wa-bubble {{
          font-size:1.05rem!important;line-height:1.55!important;
        }}
        .am-home-section {{
          background:#173a35;border:1px solid #477a70;border-radius:12px;
          padding:.75rem 1rem;color:#e4fff5;font-size:1.06rem;font-weight:800;
        }}
        @media(max-width:640px) {{
          .stApp [class*="st-key-am_feature_"],.stApp [class*="st-key-desktop_action_"] {{padding:.8rem!important;}}
          .am-object-art {{height:67px;}}
          .am-object-note {{font-size:1rem;}}
        }}


        /* Fine corner accents, not full-card artwork, keep content in focus. */
        .stApp [class*="st-key-am_feature_"], .stApp [class*="st-key-desktop_action_"] {{
          background-image:radial-gradient(ellipse at 100% 0%,rgba(69,113,102,.16),transparent 115px)!important;
          background-size:auto!important;background-repeat:no-repeat!important;
        }}
        .stApp .st-key-am_nav {{
          padding:.1rem 0 .35rem;
        }}
        .stApp .st-key-am_nav [data-testid="stHorizontalBlock"] {{
          display:flex;flex-wrap:wrap;align-items:center;column-gap:clamp(.8rem,2vw,1.5rem)!important;row-gap:.75rem!important;
        }}
        .stApp .st-key-am_nav [data-testid="stColumn"] {{
          flex:0 1 auto!important;width:auto!important;min-width:0!important;
        }}
        .stApp .st-key-am_nav [data-testid="stColumn"]:has(.st-key-top_lang_switch) {{
          margin-left:auto!important;flex:0 0 auto!important;
        }}
        @media(max-width:540px) {{
          .stApp .st-key-am_nav [data-testid="stColumn"]:has(.st-key-top_lang_switch) {{
            margin-left:0!important;flex:1 1 100%!important;
            display:flex;align-items:flex-end;
          }}
          .stApp .st-key-am_nav .st-key-top_lang_switch {{
            margin-inline-start:auto;
          }}
        }}
        .stApp .st-key-nav_home_btn {{--nav-bg:#17614f;--nav-tint:#224d40;--nav-ink:#e4f9ef;}}
        .stApp .st-key-nav_diag_btn {{--nav-bg:#80500e;--nav-tint:#52341e;--nav-ink:#fff3d9;}}
        .stApp .st-key-nav_map_btn {{--nav-bg:#34568e;--nav-tint:#294063;--nav-ink:#eaf3ff;}}
        .stApp .st-key-am_nav [data-testid="stButton"] > button {{
          color:var(--nav-ink)!important;background:var(--nav-tint)!important;
          border:1px solid var(--nav-bg)!important;border-radius:999px!important;
          min-height:3rem;max-width:100%;padding:.48rem 1.05rem!important;
          font-weight:760;gap:.44rem;
        }}
        .stApp .st-key-am_nav [data-testid="stIconMaterial"] {{
          font-size:1.3rem!important;line-height:1!important;flex-shrink:0;
        }}
        .stApp .st-key-am_nav .st-key-nav_home_btn [data-testid="stIconMaterial"],
        .stApp .st-key-am_nav .st-key-nav_diag_btn [data-testid="stIconMaterial"] {{
          font-size:1.55rem!important;
        }}
        .stApp .st-key-am_nav [data-testid="stButton"] > button p {{
          font-size:1.06rem!important;font-weight:760!important;line-height:1.3;
          white-space:normal;overflow-wrap:anywhere;
        }}
        .stApp .st-key-am_nav [data-testid="stButton"] > button:focus-visible {{
          outline:2px solid #baf4e4!important;outline-offset:2px;
        }}
        .stApp .st-key-am_nav [data-testid="stButton"] > button * {{
          color:var(--nav-ink)!important;-webkit-text-fill-color:var(--nav-ink)!important;
          opacity:1!important;
        }}
        .stApp .st-key-am_nav [data-testid="stBaseButton-primary"],
        .stApp .st-key-am_nav [data-testid="stButton"] > button[kind="primary"] {{
          color:#fff!important;background:var(--nav-bg)!important;
        }}
        .stApp .st-key-am_nav [data-testid="stBaseButton-primary"] *,
        .stApp .st-key-am_nav [data-testid="stButton"] > button[kind="primary"] * {{
          color:#fff!important;-webkit-text-fill-color:#fff!important;
        }}
        .stApp .st-key-am_nav [data-testid="stButton"] > button:hover {{filter:brightness(.93);}}
        .stApp .st-key-top_lang_switch [data-baseweb="select"] > div,
        .stApp .st-key-login_lang_select [data-baseweb="select"] > div {{
          background:#433462!important;border-color:#a18ec6!important;
          border-radius:999px!important;min-height:3rem;padding-inline:.32rem;
        }}
        .stApp .st-key-top_lang_switch {{
          width:9.1rem;max-width:100%;
        }}
        .stApp .st-key-login_lang_select {{
          width:fit-content;max-width:100%;margin-inline-start:auto;
        }}
        .stApp .st-key-login_lang_select [data-baseweb="select"] {{
          width:9.1rem;max-width:100%;
        }}
        .stApp .st-key-top_lang_switch [data-baseweb="select"] *,
        .stApp .st-key-login_lang_select [data-baseweb="select"] * {{
          color:#f6edff!important;-webkit-text-fill-color:#f6edff!important;
        }}
        .stApp .st-key-am_feature_location_status {{padding:.46rem .72rem!important;box-shadow:none;}}
        .am-location-chip {{
          display:flex;gap:.6rem;align-items:center;min-height:2.25rem;flex-wrap:wrap;
          font-size:.97rem;color:#fff2d4;
        }}
        .am-location-chip::after {{
          content:"";display:inline-block;width:40px;height:17px;margin-left:auto;flex:none;
          background-image:radial-gradient(#ffc978 1.25px,transparent 1.65px);
          background-size:7px 7px;opacity:.43;
        }}
        .am-location-chip .am-chip-icon {{
          display:inline-grid;place-items:center;flex:none;width:27px;height:27px;border-radius:50%;
          background:#2c624e;color:#effff6;font-weight:800;
        }}
        .am-location-chip .am-chip-radius {{
          background:#644526;color:#ffe6b9;font-size:.86rem;font-weight:750;
          padding:.2rem .5rem;border-radius:7px;
        }}
        .am-project-footer {{
          display:flex;justify-content:center;
          margin-top:clamp(1.9rem,5vw,3.5rem);padding:1.15rem 0 .2rem;
          border-top:1px solid #6b6c87;
        }}
        .am-credit-chip {{
          display:inline-flex;width:fit-content;max-width:100%;box-sizing:border-box;
          align-items:center;gap:.48rem;background:#32234b;border:1px solid #8c71b0;
          padding:.25rem .76rem .25rem .28rem;border-radius:999px;color:#f7ecff;
        }}
        .am-credit-chip .am-credit-copy {{
          display:flex;gap:.4rem;align-items:baseline;flex-wrap:wrap;min-width:0;
        }}
        .am-credit-chip .am-credit-monogram {{
          display:inline-grid;place-items:center;width:29px;height:29px;border-radius:50%;
          background:#59417c;color:#fff;font-size:.71rem;font-weight:800;flex:none;
        }}
        .am-credit-chip .am-credit-label {{font-size:.89rem;color:#e5d2f8;font-weight:700;}}
        .am-credit-chip .am-credit-name {{
          color:#f7ecff;font-size:1.15rem;font-weight:850;line-height:1.28;overflow-wrap:anywhere;
        }}
        .stApp .st-key-am_feature_signin_google {{
          --tile-bg:#1b3452;--tile-ink:#e8f6ff;--tile-border:#5f8db3;
        }}
        /* Keep Google access legible despite the legacy white secondary-button style. */
        .stApp .st-key-am_feature_signin_google .st-key-btn_signin_google button {{
          background:#244964!important;border-color:#80b4d1!important;
          color:#f5fbff!important;min-height:48px;
        }}
        .stApp .st-key-am_feature_signin_google .st-key-btn_signin_google button * {{
          color:#f5fbff!important;-webkit-text-fill-color:#f5fbff!important;
        }}
        .stApp .st-key-am_feature_signin_google .st-key-btn_signin_google button:hover {{
          background:#2e5574!important;border-color:#9dcbeb!important;
        }}
        .stApp .st-key-am_feature_signin_google .st-key-btn_signin_google button:focus-visible {{
          outline:2px solid #a9dcff!important;outline-offset:3px;
        }}
        .stApp .st-key-am_feature_signin_gmail {{
          --tile-bg:#392857;--tile-ink:#f6eaff;--tile-border:#8468aa;
        }}


        .stApp .am-roadside-hero {{
          display:grid;grid-template-columns:minmax(0,1.02fr) minmax(0,1fr);
          border:1px solid #436977;background:linear-gradient(115deg,#112b38,#1a394c);
          min-height:280px;
        }}
        .stApp .am-roadside-hero .am-hero-copy {{width:auto;max-width:none;padding:2rem 2.25rem;}}
        .stApp .am-roadside-hero .am-hero-kicker {{color:#a6f5e4;letter-spacing:.09em;}}
        .stApp .am-roadside-hero .am-hero-copy p {{color:#e8f4fa;font-size:1.07rem;}}
        .am-roadside-art {{align-self:end;display:grid;place-items:end;min-width:0;}}
        .am-roadside-art svg {{display:block;width:100%;height:auto;}}
        @media(max-width:700px) {{
          .stApp .am-roadside-hero {{grid-template-columns:1fr;min-height:0;}}
          .stApp .am-roadside-hero .am-hero-copy {{padding:1.35rem 1.4rem .25rem;}}
          .am-roadside-art svg {{max-height:196px;}}
        }}
        .stApp [data-testid="stSidebar"] .am-brand-lockup span,
        .stApp [data-testid="stSidebar"] .am-profile-name {{
          color:#f9fdff!important;-webkit-text-fill-color:#f9fdff!important;
          font-size:1.07rem;line-height:1.38;
        }}
        .stApp [data-testid="stSidebar"] .am-profile-email,
        .stApp [data-testid="stSidebar"] .am-profile-title,
        .stApp [data-testid="stSidebar"] .am-driver-region {{
          color:#e2f3ff!important;-webkit-text-fill-color:#e2f3ff!important;
          font-size:.91rem;line-height:1.45;
        }}
        .stApp [data-testid="stSidebar"] .am-profile-status,
        .stApp [data-testid="stSidebar"] .am-driver-tools span {{
          color:#f3fff9!important;-webkit-text-fill-color:#f3fff9!important;
          font-size:.83rem;
        }}
        .stApp [data-testid="stSidebar"] [data-testid="stWidgetLabel"] *,
        .stApp [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] > p > strong,
        .stApp [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{
          color:#f1f8ff!important;-webkit-text-fill-color:#f1f8ff!important;
        }}
        .stApp [data-testid="stSidebar"] [data-testid="stButton"] button,
        .stApp [data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button {{
          background:#253f55!important;border-color:#7293a7!important;
          color:#f6fcff!important;-webkit-text-fill-color:#f6fcff!important;
        }}
        .stApp [data-testid="stSidebar"] [data-testid="stButton"] button *,
        .stApp [data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button * {{
          color:#f6fcff!important;-webkit-text-fill-color:#f6fcff!important;background:transparent!important;
        }}
        .stApp [data-testid="stSidebar"] [data-testid="stButton"] button:hover,
        .stApp [data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button:hover {{
          background:#315675!important;
        }}

        /* Full-screen workshop photo; the darker center keeps labels easy to read. */
        .stApp [data-testid="stAppViewContainer"], .stApp[data-testid="stAppViewContainer"] {{
          color:#eef6fa;
          background-color:#101d2c!important;
          background-image:linear-gradient(105deg,rgba(10,23,35,.68) 0%,rgba(10,23,35,.84) 42%,
                           rgba(10,23,35,.79) 67%,rgba(12,25,38,.66) 100%),{wallpaper_layer}!important;
          background-size:cover,cover!important;background-position:center,55% 50%!important;
          background-attachment:fixed,fixed!important;background-repeat:no-repeat,no-repeat!important;
        }}
        @media(max-width:700px) {{
          .stApp [data-testid="stAppViewContainer"], .stApp[data-testid="stAppViewContainer"] {{
            background-position:center,58% center!important;
          }}
        }}
        .stApp [data-testid="stHeader"] {{
          background-color:rgba(11,25,39,.92)!important;border-color:#324b5a!important;
        }}
        .stApp [data-testid="stVerticalBlockBorderWrapper"] {{
          background:#162c3c!important;border-color:#3d5e71!important;
        }}
        .stApp .am-page-head {{
          background:#18394b;border-left-color:#66cbb0;
        }}
        .stApp .am-page-head h2,.stApp .am-page-head p {{color:#ebf9ff!important;}}
        .stApp .am-page-head .am-hero-kicker {{color:#a0e9d7!important;}}
        .stApp [data-testid="stMain"] [data-baseweb="input"],.stApp [data-testid="stMain"] [data-baseweb="base-input"],
        .stApp [data-testid="stMain"] [data-baseweb="select"] > div {{
          background:#172b3f;color:#f0f7ff;border-color:#587385!important;
        }}
        .stApp [data-testid="stMain"] input,.stApp [data-testid="stMain"] textarea {{
          color:#f5faff!important;-webkit-text-fill-color:#f5faff!important;
        }}
        .stApp [data-testid="stMain"] input::placeholder,.stApp [data-testid="stMain"] textarea::placeholder {{
          color:#bacedb!important;-webkit-text-fill-color:#bacedb!important;opacity:1;
        }}
        .stApp [data-testid="stMain"] .stButton > button[kind="secondary"],
        .stApp [data-testid="stMain"] [data-testid="stBaseButton-secondary"] {{
          background:#1d3d50;color:#f2fbff!important;border-color:#58798b!important;
        }}
        .stApp [data-testid="stMain"] .stButton > button[kind="secondary"] p,
        .stApp [data-testid="stMain"] [data-testid="stBaseButton-secondary"] p {{
          color:#f2fbff!important;
        }}
        .stApp [data-testid="stMain"] a {{color:#9be7d5;}}
        .stApp [data-testid="stMain"] [data-testid="stLinkButton"] a {{
          background:#1d3d50;color:#eefbff!important;border-color:#58798b!important;
        }}
        .stApp [data-testid="stMain"] [data-testid="stLinkButton"] a p {{color:#eefbff!important;}}
        .stApp [data-testid="stMain"] .am-object-note {{text-wrap:pretty;}}
        .stApp [data-testid="stMain"] [data-testid="stCaptionContainer"] code {{color:#eff8ff;}}

        .stApp [data-testid="stSidebar"] [data-testid="stForm"] {{
          background:#1c3344!important;border:1px solid #587486!important;
        }}
        .stApp [data-testid="stSidebar"] [data-baseweb="input"],
        .stApp [data-testid="stSidebar"] [data-baseweb="base-input"],
        .stApp [data-testid="stSidebar"] [data-baseweb="input"] > div,
        .stApp [data-testid="stSidebar"] [data-baseweb="select"] > div {{
          background:#284757!important;color:#eefbff!important;border-color:#7696a4!important;
        }}
        .stApp [data-testid="stSidebar"] [data-baseweb="select"] *,
        .stApp [data-testid="stSidebar"] [data-baseweb="input"] input,
        .stApp [data-testid="stSidebar"] input {{
          color:#eefbff!important;-webkit-text-fill-color:#eefbff!important;caret-color:#eefbff!important;
        }}
        .stApp [data-testid="stSidebar"] input::placeholder {{
          color:#c3dce5!important;-webkit-text-fill-color:#c3dce5!important;opacity:1!important;
        }}
        .stApp [data-testid="stSidebar"] [data-baseweb="select"] svg {{
          color:#eefbff!important;fill:#eefbff!important;
        }}
        .stApp [data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button,
        .stApp [data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button p {{
          color:#e8fcf5!important;-webkit-text-fill-color:#e8fcf5!important;background:#285950!important;
        }}
        .stApp [data-baseweb="popover"] [role="listbox"],
        .stApp [data-baseweb="popover"] [role="option"] {{
          background:#284757!important;color:#eefbff!important;
        }}
        .stApp [data-baseweb="popover"] [role="option"] * {{color:#eefbff!important;}}
        .stApp [data-baseweb="popover"] [role="option"]:hover,
        .stApp [data-baseweb="popover"] [role="option"][aria-selected="true"] {{
          background:#365c6d!important;
        }}
        .stApp .st-key-am_feature_gps {{--tile-bg:#28354a;--tile-border:#687d9b;--tile-ink:#eff6ff;}}
        .stApp .st-key-am_feature_location_status {{--tile-bg:#2d3d42;--tile-border:#748e89;--tile-ink:#ecf8f4;}}
        .stApp .st-key-am_feature_workshop_notices {{--tile-bg:#293c45;--tile-border:#65858d;--tile-ink:#effbfc;}}
        .stApp .st-key-am_feature_workshop_notices [data-testid="stAlertContainer"],
        .stApp .st-key-am_feature_workshop_notices [data-testid="stAlert"] {{
          background:#3a4648!important;border:1px solid #a48a5a!important;color:#fff4da!important;
        }}
        .stApp .st-key-am_feature_workshop_notices [data-testid="stAlertContainer"] p,
        .stApp .st-key-am_feature_workshop_notices [data-testid="stAlert"] p {{
          color:#fff4da!important;-webkit-text-fill-color:#fff4da!important;
        }}
        .stApp .st-key-am_feature_gps iframe {{background:#28354a!important;border-radius:9px;}}
        .stApp .st-key-am_feature_location_status .am-location-chip {{color:#ecf8f4!important;}}
        .stApp .st-key-am_feature_location_status [data-testid="stButton"] button,
        .stApp .st-key-am_feature_gps [data-testid="stButton"] button,
        .stApp .st-key-am_feature_workshop_notices [data-testid="stButton"] button {{
          background:#345062!important;border-color:#7893a3!important;
        }}
        .stApp .st-key-am_feature_location_status [data-testid="stButton"] button *,
        .stApp .st-key-am_feature_gps [data-testid="stButton"] button *,
        .stApp .st-key-am_feature_workshop_notices [data-testid="stButton"] button * {{
          color:#f6fbff!important;-webkit-text-fill-color:#f6fbff!important;
        }}

        .stApp .st-key-result_new_check [data-testid="stButton"] > button {{
          background:#294657!important;border:1px solid #85a5b6!important;min-height:2.85rem;
        }}
        .stApp .st-key-result_find_workshop [data-testid="stButton"] > button {{
          background:#155941!important;border:1px solid #8dc9b3!important;min-height:2.85rem;
        }}
        .stApp .st-key-result_new_check [data-testid="stButton"] > button *,
        .stApp .st-key-result_find_workshop [data-testid="stButton"] > button * {{
          color:#f6fbff!important;-webkit-text-fill-color:#f6fbff!important;
          opacity:1!important;
        }}
        .stApp .st-key-result_new_check [data-testid="stIconMaterial"],
        .stApp .st-key-result_find_workshop [data-testid="stIconMaterial"] {{
          font-size:1.38rem!important;
        }}
        .am-brand-lockup {{
            display:flex;align-items:center;gap:.65rem;color:#f1faf8;
            font-size:1rem;font-weight:800;letter-spacing:-.02em;
        }}
        .am-brand-lockup svg {{height:36px;width:36px;flex:none;display:block;}}
        .stApp [data-testid="stSidebar"],
        .stApp [data-testid="stSidebar"] [data-testid="stSidebarContent"] {{
          background:#132735!important;color:#f3fbff;
        }}
        .stApp [data-testid="stSidebar"] .am-driver-brand {{
          padding:1rem;border:1px solid #6fa99f;border-radius:16px;
          background:#174b48!important;color:#f2fffc;
        }}
        .am-driver-brand .am-brand-lockup {{
          background:transparent!important;border:0!important;padding:0!important;box-shadow:none!important;
          color:#f2fffc!important;margin:0 0 .65rem!important;
        }}
        .am-driver-brand .am-driver-region {{
          color:#bbede4;font-size:.82rem;font-weight:700;margin:.2rem 0 .65rem;
        }}
        .am-driver-brand .am-driver-tools {{
          display:flex;flex-wrap:wrap;gap:.3rem;
        }}
        .am-driver-tools span {{
          color:#edfdfa;background:#102f35!important;border:1px solid #70a39d;padding:.24rem .52rem;border-radius:20px;
          font-size:.78rem;font-weight:700;
        }}
        .stApp [data-testid="stSidebar"] .am-driver-profile {{
          display:grid;gap:.32rem;padding:.85rem .95rem;border:1px solid #7798b6;
          background:#26415b!important;color:#f1f8ff;border-radius:14px;
        }}
        .am-driver-profile .am-profile-title {{
          font-size:.79rem;font-weight:750;color:#aed2ed;
        }}
        .am-driver-profile .am-profile-name {{
          font-size:1.03rem;font-weight:800;overflow-wrap:anywhere;
        }}
        .am-driver-profile .am-profile-email {{
          color:#d8e7f3;font-size:.86rem;overflow-wrap:anywhere;
        }}
        .am-driver-profile .am-profile-status {{
          width:fit-content;padding:.22rem .45rem;border-radius:8px;
          background:#123e3a!important;border:1px solid #6c9f99;color:#daf9ef;font-size:.77rem;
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

        .loc-header-banner {{
            background: linear-gradient(120deg, #003d33 0%, #005a4c 100%);
            color: #ffffff;
            border-radius: 14px;
            padding: 16px 20px;
            margin-bottom: 14px;
            border: 1px solid #00695c;
            box-shadow: 0 4px 14px rgba(0, 61, 51, 0.14);
        }}
        .loc-header-title {{
            font-size: 1.35rem;
            font-weight: 800;
            margin: 0 0 4px 0;
            color: #ffffff;
        }}
        .loc-header-sub {{
            font-size: 0.92rem;
            color: #d8f3ee;
            margin: 0;
        }}

        .loc-status-box {{
            background: #f1faf8;
            border: 1px solid #80cbc4;
            border-left: 5px solid #004d40;
            border-radius: 12px;
            padding: 14px 16px;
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

        .brand-title-bar {{
            padding: clamp(1.3rem, 4vw, 3.25rem);
            border-radius: 22px;
            background: linear-gradient(135deg, #092c27, #12614e);
        }}
        .brand-title-bar h1 {{font-size: clamp(1.7rem, 6vw, 3.4rem); letter-spacing: -.045em;}}
        .hero-copy {{color: #d3ece0; max-width: 52ch; margin: .6rem 0 0; line-height: 1.55;}}
        .brand-pill {{color: #fff1cc; border-color: #c4ab70;}}
        .demo-label {{background: #fff1cc; color: #674a09; padding: .65rem 1rem; border-radius: 10px;}}
        [data-testid="stHorizontalBlock"] > div {{ min-width: 0; }}
        @media (max-width: 640px) {{
            .block-container {{padding-left: .9rem; padding-right: .9rem;}}
            [data-testid="stHorizontalBlock"] {{flex-wrap: wrap; gap: .6rem;}}
            [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{flex: 1 1 100% !important; width: 100% !important;}}
            .wa-bubble {{max-width: 94%; overflow-wrap: anywhere;}}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


# ==============================================================================
# 8. OBJECT-FORM SIGN-IN SCREEN
# ==============================================================================

def render_project_footer() -> None:
    title = TEXTS[st.session_state.ui_language]["team_title"]
    creator_label = title.split(" / ", 1)[0]
    st.markdown(
        '<footer class="am-project-footer"><div class="am-credit-chip">'
        '<span class="am-credit-monogram" aria-hidden="true">FU</span>'
        f'<span class="am-credit-copy"><span class="am-credit-label">{escape(creator_label)}</span>'
        f'<strong class="am-credit-name">{escape(PROJECT_CREDIT)}</strong></span></div></footer>',
        unsafe_allow_html=True,
    )


def render_signin_screen() -> None:
    lang = st.session_state.ui_language
    t = TEXTS[lang]
    is_urdu = lang == "اردو (Urdu)"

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

    render_roadside_hero(t["hero_badge"], t["hero_desc"], rtl=is_urdu)
    section_header(t["signin_title"], "Account access", "", rtl=is_urdu)
    if os.getenv("ASAAN_ENABLE_DEMO") == "1" and st.button(
        "Open hackathon demo", type="primary", key="enter_demo"
    ):
        st.session_state.demo_mode = True
        st.session_state.page = "1. Home"
        st.rerun()

    settings = account_settings(_get_secret_or_env)
    _, auth_column, _ = st.columns([.55, 2.25, .55])
    with auth_column:
        if settings:
            with st.container(key="am_feature_signin_password"):
                render_accounts(settings)
        else:
            st.caption("Password accounts aren’t active yet. You can still use your existing Gmail code or Google sign-in.")
            render_legacy_email_access()
        render_google_alternative()



def render_google_alternative() -> None:
    with st.container(key="am_feature_signin_google"):
        st.markdown("#### Or use your Google account")
        if st.button("Continue with Google", type="secondary", use_container_width=True, key="btn_signin_google"):
            try:
                cfg = st.secrets.get("auth", {})
                if cfg.get("google", {}).get("client_id"):
                    st.login("google")
                elif cfg.get("client_id"):
                    st.login()
                else:
                    st.error("Google sign-in is not configured. Try the email option.")
            except Exception as exc:
                logger.warning("Google sign-in unavailable: %s", type(exc).__name__)
                st.error("Google sign-in could not start. Try again or use the email option.")



def render_legacy_email_access() -> None:
    with st.container(key="am_feature_signin_gmail"):
        st.markdown("#### ✉️ Sign in with Gmail")
        st.caption("We send a 6-digit verification code to your Gmail inbox.")

        with st.form("email_signin_form", clear_on_submit=False):
            email_in = st.text_input("Your Gmail Address", placeholder="e.g., name@gmail.com")
            code_in = st.text_input("6-Digit Code From Gmail", max_chars=6, type="password", placeholder="Enter code received in Gmail")
            b1, b2 = st.columns(2)
            with b1:
                send_code_btn = st.form_submit_button("📧 Send Code to Gmail", use_container_width=True)
            with b2:
                verify_btn = st.form_submit_button("✅ Verify & Sign In", type="primary", use_container_width=True)

        email_valid = bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email_in.strip()))

        if send_code_btn:
            target = email_in.strip().lower()
            if not email_valid or not target.endswith("@gmail.com"):
                st.error("Please enter a valid @gmail.com address.")
            elif time.time() - float(st.session_state.email_otp_last_sent_at or 0) < 60:
                st.warning("Please wait 60 seconds before requesting another code.")
            else:
                code = f"{secrets.randbelow(900000) + 100000:06d}"
                sent, detail = send_verification_email(target, code)
                st.session_state.email_sent_real = sent
                st.session_state.email_feedback = "" if sent else "We could not send a verification code right now. Try again later."
                if not sent:
                    logger.warning("Email verification delivery did not succeed")
                st.session_state.email_otp_last_sent_at = time.time()
                if sent:
                    st.session_state.email_otp = code
                    st.session_state.email_otp_target = target
                    st.session_state.email_otp_expires_at = time.time() + 300
                    st.session_state.email_otp_attempts = 0
                else:
                    st.session_state.email_otp = ""
                    st.session_state.email_otp_target = ""
                    st.session_state.email_otp_expires_at = 0.0

        if st.session_state.email_feedback:
            if st.session_state.email_sent_real:
                st.success(f"Code sent to {st.session_state.email_otp_target}. It expires in 5 minutes; check Inbox and Spam.")
            else:
                st.error(st.session_state.email_feedback)

        if verify_btn:
            target = email_in.strip().lower()
            if not email_valid or not target.endswith("@gmail.com"):
                st.error("Please enter a valid @gmail.com address.")
            elif not st.session_state.email_otp or target != st.session_state.email_otp_target:
                st.error("Request a new code for this Gmail address first.")
            elif time.time() > float(st.session_state.email_otp_expires_at or 0):
                st.session_state.email_otp = ""
                st.error("The code expired. Request a new one.")
            elif int(st.session_state.email_otp_attempts) >= 5:
                st.session_state.email_otp = ""
                st.error("Too many incorrect attempts. Request a new code.")
            elif not re.fullmatch(r"\d{6}", code_in.strip()) or not secrets.compare_digest(code_in.strip(), st.session_state.email_otp):
                st.session_state.email_otp_attempts += 1
                st.error("Invalid verification code.")
            else:
                display_n = target.split("@")[0].replace(".", " ").title()
                profile = {"name": display_n, "email": target, "provider": "Gmail OTP"}
                save_registered_user(target, profile)
                st.session_state.user_account = profile
                st.session_state.is_authenticated = True
                st.session_state.email_otp = ""
                st.session_state.email_otp_target = ""
                st.session_state.email_feedback = ""
                st.rerun()



# ==============================================================================
# 9. NAVIGATION & SIDEBAR
# ==============================================================================

def render_top_nav() -> None:
    lang = st.session_state.ui_language
    t = TEXTS[lang]

    with st.container(key="am_nav"):
        c1, c2, c3, c4 = st.columns([1.1, 1.5, 1.6, 1.1])
        with c1:
            if st.button(
                t["nav_home"],
                type="primary" if st.session_state.page == "1. Home" else "secondary",
                icon=":material/home:",
                use_container_width=False,
                key="nav_home_btn",
            ):
                st.session_state.page = "1. Home"
                st.rerun()
        with c2:
            if st.button(
                t["nav_diag"],
                type="primary" if st.session_state.page == "2. AI Vehicle Diagnosis" else "secondary",
                icon=":material/auto_awesome:",
                use_container_width=False,
                key="nav_diag_btn",
            ):
                st.session_state.page = "2. AI Vehicle Diagnosis"
                st.rerun()
        with c3:
            if st.button(
                t["nav_map"],
                type="primary" if st.session_state.page == "3. Find Mechanics & Map" else "secondary",
                icon=":material/location_on:",
                use_container_width=False,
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


def reset_driver_session() -> None:
    close_managed_session()
    language = st.session_state.get("ui_language", "English")
    st.session_state.clear()
    st.session_state.ui_language = language
    st.query_params.clear()


def render_sidebar() -> None:
    lang = st.session_state.ui_language
    acct = st.session_state.user_account

    with st.sidebar:
        region, profile, signed_in, tools = {
            "English": ("Roadside help in Pakistan", "Driver profile", "Signed in", ("Visual checks", "Voice", "Live GPS", "Free to use")),
            "Roman Urdu": ("Pakistan mein roadside madad", "Driver profile", "Signed in", ("Tasveer", "Awaaz", "Live GPS", "Muft")),
            "اردو (Urdu)": ("پاکستان میں روڈ سائیڈ مدد", "ڈرائیور پروفائل", "سائن اِن", ("تصویر", "آواز", "لائیو مقام", "مفت")),
        }[lang]
        badges = "".join(f"<span>{escape(label)}</span>" for label in tools)
        rtl = ' dir="rtl"' if lang == "اردو (Urdu)" else ""
        st.markdown(
            f'<div class="am-driver-brand"{rtl}>'
            f'<div class="am-brand-lockup">{BRAND_MARK_SVG}<span>Asaan Mechanic&#39;s</span></div>'
            f'<div class="am-driver-region">{escape(region)}</div>'
            f'<div class="am-driver-tools">{badges}</div></div>',
            unsafe_allow_html=True,
        )
        name = escape(str(acct.get("name") or "Driver"))
        email = escape(str(acct.get("email") or ""))
        provider = escape(str(acct.get("provider") or ""))
        email_line = f'<span class="am-profile-email" dir="ltr">{email}</span>' if email else ""
        method = f" · {provider}" if provider else ""
        st.markdown(
            f'<div class="am-driver-profile"{rtl}><span class="am-profile-title">{escape(profile)}</span>'
            f'<span class="am-profile-name">{name}</span>{email_line}'
            f'<span class="am-profile-status">{escape(signed_in)}{method}</span></div>',
            unsafe_allow_html=True,
        )
        if st.button("🚪 Sign Out", use_container_width=True, key="sb_logout_btn"):
            reset_driver_session()
            try:
                if getattr(st.user, "is_logged_in", False):
                    st.logout()
            except Exception:
                logger.warning("Identity provider sign-out could not complete")
            st.rerun()

        st.divider()
        st.markdown("**My Vehicles**")
        if not st.session_state.saved_vehicles:
            st.caption("No saved vehicles yet. Add one below.")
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
                    remaining = [v for i, v in enumerate(st.session_state.saved_vehicles) if i != idx]
                    if save_managed_vehicles(remaining):
                        st.session_state.saved_vehicles = remaining
                        st.rerun()

        with st.form("sb_add_vehicle_form", clear_on_submit=True):
            st.markdown("**Add Vehicle**")
            v_t = st.selectbox("Type", VEHICLE_TYPES, key="sb_vt")
            v_m = st.text_input("Model", placeholder="e.g., Honda CG 125", key="sb_vm")
            v_f = st.selectbox("Fuel", FUEL_TYPES, key="sb_vf")
            if st.form_submit_button("Save Vehicle", use_container_width=True) and v_m.strip():
                candidate = st.session_state.saved_vehicles + [{
                    "name": v_m.strip(), "type": v_t, "model": v_m.strip()[:70], "fuel": v_f,
                }]
                if len(candidate) > 10:
                    st.warning("You can save up to 10 vehicles.")
                elif save_managed_vehicles(candidate):
                    st.session_state.saved_vehicles = candidate
                    st.rerun()


# ==============================================================================
# 10. PAGE 1: OBJECT-FORM HOME DASHBOARD
# ==============================================================================

HOME_ACTIONS = {
    "English": [
        ("Check a breakdown", "Check symptoms. See what to do next.", "Start a breakdown check"),
        ("Photo & voice", "Show the problem or record it.", "Use photo or voice"),
        ("Find a workshop", "See nearby shops on the map.", "Find nearby workshops"),
    ],
    "Roman Urdu": [
        ("Gaari ka masla check karein", "Masla likhein. Agla qadam dekhein.", "Check shuru karein"),
        ("Photo aur awaaz", "Photo bhejein ya mic mein bolein.", "Photo ya mic kholein"),
        ("Workshop dhoondein", "Map par qareebi shops dekhein.", "Qareebi workshops"),
    ],
    "اردو (Urdu)": [
        ("گاڑی کا مسئلہ چیک کریں", "مسئلہ لکھیں۔ اگلا قدم دیکھیں۔", "جانچ شروع کریں"),
        ("تصویر اور آواز", "تصویر بھیجیں یا مائیک میں بولیں۔", "تصویر یا مائیک کھولیں"),
        ("ورکشاپ تلاش کریں", "نقشے پر قریبی ورکشاپ دیکھیں۔", "قریبی ورکشاپس"),
    ],
}


def feature_heading(number: str, title: str, body: str = "") -> None:
    st.markdown(
        f'<div class="am-feature-heading"><span class="am-feature-step" aria-hidden="true">{escape(number)}</span>'
        f'<div><h3>{escape(title)}</h3><p>{escape(body)}</p></div></div>',
        unsafe_allow_html=True,
    )


FEATURE_ART = (
    '<path d="M38 60a44 44 0 0 1 88 0H38Z"/><path d="M52 47l6 4m11-18 3 7m12-11v7m16 1-4 7m17 3-6 4M83 57l17-19"/><circle cx="82" cy="58" r="4" fill="currentColor"/><path d="M151 33l14 24h-28l14-24Zm0 8v6m0 5v1"/>',
    '<rect x="26" y="20" width="74" height="52" rx="9"/><circle cx="78" cy="36" r="5"/><path d="m34 64 18-18 17 15 9-8 13 11m22-20v6m10-13v20m10-31v42m10-34v26m10-20v14m10-10v6"/>',
    '<path opacity=".45" d="M18 57l32-36 40 18 55-20 31 34M21 37l39 27 32-15 32 14 42-29M50 21l10 43m30-25 2 10m53-30-21 44"/><path d="M28 63c28 0 26-22 49-22 14 0 21 12 36 12h32" stroke-dasharray="4 6"/><circle cx="28" cy="63" r="5"/><path fill="currentColor" d="M146 31a10 10 0 0 0-10 10c0 6 7 14 10 18 3-4 10-12 10-18a10 10 0 0 0-10-10Z"/><circle cx="146" cy="41" r="3.5" fill="#103b31" stroke="none"/>',
)


def render_feature_art(index: int) -> None:
    st.markdown(
        f'<div class="am-object-art" aria-hidden="true"><svg viewBox="0 0 200 92" '
        f'fill="none" stroke="currentColor" stroke-width="3.5" stroke-linecap="round" '
        f'stroke-linejoin="round">{FEATURE_ART[index]}</svg></div>',
        unsafe_allow_html=True,
    )


def render_home() -> None:
    lang = st.session_state.ui_language
    t = TEXTS[lang]
    eyebrow = {
        "English": "Driver dashboard · Pakistan",
        "Roman Urdu": "Driver dashboard · Pakistan",
        "اردو (Urdu)": "ڈرائیور ڈیش بورڈ · پاکستان",
    }[lang]
    render_roadside_hero(eyebrow, t["hero_desc"], rtl=lang == "اردو (Urdu)")
    heading = {"English": "What do you need today?", "Roman Urdu": "Aaj kis cheez mein madad chahiye?", "اردو (Urdu)": "آج کس چیز میں مدد چاہیے؟"}[lang]
    st.markdown(f'<div class="am-home-section">{escape(heading)}</div>', unsafe_allow_html=True)
    pages = ("2. AI Vehicle Diagnosis", "2. AI Vehicle Diagnosis", "3. Find Mechanics & Map")
    keys = ("home_obj_photo", "home_obj_media", "home_obj_gps")
    for idx, (column, data) in enumerate(zip(st.columns(3), HOME_ACTIONS[lang])):
        title, description, button_label = data
        with column, st.container(key=f"desktop_action_{idx}"):
            render_feature_art(idx)
            st.markdown(f"### {title}")
            st.markdown(f'<p class="am-object-note">{escape(description)}</p>', unsafe_allow_html=True)
            if st.button(button_label, type="primary",
                         use_container_width=True, key=keys[idx]):
                st.session_state.diagnosis_entry = "media" if idx == 1 else "text"
                st.session_state.page = pages[idx]
                st.rerun()


# ==============================================================================
# 11. PAGE 2: OBJECT-FORM VISUAL & VOICE AI DIAGNOSIS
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


def render_diagnosis_answer(history: List[Dict[str, Any]], image_answer: bool) -> None:
    if not image_answer:
        for turn in history:
            render_whatsapp_chat_bubble(turn.get("role", "assistant"), turn.get("content", ""))
        return
    answer = next((t.get("content", "") for t in reversed(history) if t.get("role") == "assistant"), "")
    if not answer:
        return
    category = st.session_state.get("last_visual_category", "dashboard")
    symptom = next((turn.get("content", "") for turn in reversed(history) if turn.get("role") == "user"), "")
    vehicle = representative_vehicle(st.session_state.get("vehicle_type", "Car"), str(symptom))
    language = st.session_state.get("ui_language", "English")
    urgent = bool(st.session_state.get("escalate_needed"))
    with st.container(key="am_feature_guide_intro"):
        st.markdown("#### Visual guide")
        st.info("Example vehicle. These are safe next steps, not a confirmed diagnosis or a repair procedure.")
    with st.container(key="am_guide_steps"):
        for idx, (column, (svg, title, description)) in enumerate(zip(st.columns(3), illustrated_steps(vehicle, category, language, urgent))):
            with column, st.container(key=f"am_feature_visual_step_{idx}"):
                st.image(svg, use_container_width=True)
                feature_heading(str(idx + 1), title, description)
    with st.container(key="am_guide_explanation"):
        with st.expander("Read the AI's explanation"):
            st.text(clean_diagnosis_text(answer))


def render_diagnosis() -> None:
    lang = st.session_state.ui_language

    section_header(TEXTS[lang]["nav_diag"], "01 / Driver workspace", "Describe the symptom or use a photo or voice note.", rtl=lang == "اردو (Urdu)")
    answer_format = st.radio(
        "Answer format", ["Text answer", "Image answer"], horizontal=True, key="diagnosis_answer_format",
        help="Image answer shows three illustrated next steps for a sample vehicle, with the full explanation optional.",
    )
    image_answer = answer_format == "Image answer"
    if st.session_state.demo_mode:
        st.caption("This walkthrough uses a sample symptom. No vehicle data is sent.")
        if st.button("Show example: engine overheating", type="primary", key="demo_check"):
            st.session_state.last_visual_category = "overheating"
            st.session_state.chat_history = [
                {"role": "user", "content": "My engine temperature warning came on."},
                {"role": "assistant", "content": "Pull over safely, switch off the engine, and turn on hazard lights. Do not open a hot radiator cap. Arrange professional help before driving again."},
            ]
        if st.session_state.chat_history:
            render_diagnosis_answer(st.session_state.chat_history, image_answer)
            if st.button("Find a sample workshop", key="demo_find"):
                st.session_state.page = "3. Find Mechanics & Map"
                st.rerun()
        return
    with st.container(key="am_breakdown_notice"):
        st.warning("If you notice brake failure, smoke, a fuel leak or overheating, stop safely and get professional help. Never open a hot radiator cap.")
    if get_api_key() is None:
        st.info("AI checks are not available in this deployment. Workshop search still works.")
    else:
        with st.container(key="am_breakdown_privacy"):
            with st.expander("Privacy note"):
                st.markdown("Submitted text, photos and audio are sent to our AI provider. Leave out license plates, faces and contact details.")

    with st.container(key="am_feature_vehicle"):
        feature_heading("1", "Your vehicle", "Model is optional.")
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

    with st.container(key="am_feature_check_methods"):
        labels = ["Type symptoms", "Photo", "Voice & shortcuts"]
        if st.session_state.diagnosis_entry == "media":
            photo_tab, voice_tab, text_tab = st.tabs([labels[1], labels[2], labels[0]])
        else:
            text_tab, photo_tab, voice_tab = st.tabs(labels)
        with text_tab:
            feature_heading("2A", "Describe the symptom", "Example: engine turns but won’t start.")
            with st.form("text_chat_form", clear_on_submit=True):
                tc_in, tc_btn = st.columns([4.2, 1.1])
                with tc_in:
                    typed_msg = st.text_input(
                        "Ask AI",
                        label_visibility="collapsed",
                        max_chars=1000,
                        placeholder="Type in Easy English, Roman Urdu, or Urdu (e.g., gari garam ho rahi hai / brake soft hai)...",
                    )
                with tc_btn:
                    send_txt_btn = st.form_submit_button("Check symptoms", type="primary", use_container_width=True, disabled=get_api_key() is None)

            if send_txt_btn and typed_msg and typed_msg.strip():
                with st.spinner("Analyzing..."):
                    send_diagnosis_message(typed_msg.strip())
                st.rerun()

        with photo_tab:
            feature_heading("2B", "Photo check", "Upload or take a photo. Hide faces and plates.")
            with st.form("photo_diagnosis_form", clear_on_submit=False):
                pc1, pc2 = st.columns(2)
                with pc1:
                    up_img = st.file_uploader("Upload Photo", type=["jpg", "jpeg", "png", "webp"], key="vis_up")
                with pc2:
                    cam_img = st.camera_input("Camera Photo", key="vis_cam")
                p_note = st.text_input("Short Note (Optional)", placeholder="e.g., gari garam ho rahi / tyre cut", key="vis_note")
                analyze_sub = st.form_submit_button("Check photo", type="primary", use_container_width=True, disabled=get_api_key() is None)

            active_img = cam_img if cam_img is not None else up_img
            if active_img is not None:
                st.image(active_img, width=220)

            if analyze_sub:
                if active_img is None:
                    st.warning("Please upload or capture a photo first.")
                else:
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

        with voice_tab:
            feature_heading("2C", "Voice and common issues", "Record a note or pick a symptom.")
            vc1, vc2 = st.columns([1.4, 1.6])
            with vc1:
                audio_val = st.audio_input("🎤 Tap Mic to Record Issue", key="voice_mic_input")
                if audio_val is not None:
                    if st.button("🗣️ Send Voice to AI", type="primary", use_container_width=True, key="send_voice_btn", disabled=get_api_key() is None):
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
                if lang == "اردو (Urdu)":
                    chips = QUICK_CHIPS_UR
                elif lang == "Roman Urdu":
                    chips = QUICK_CHIPS_ROMAN
                else:
                    chips = QUICK_CHIPS_EN
                st.caption("Tap a quick issue card:")
                cc1, cc2 = st.columns(2)
                for idx, ch in enumerate(chips):
                    target_col = cc1 if idx % 2 == 0 else cc2
                    with target_col:
                        if st.button(ch["label"], key=f"chip_{idx}", use_container_width=True, disabled=get_api_key() is None):
                            with st.spinner("Checking..."):
                                send_diagnosis_message(ch["prompt"])
                            st.rerun()

    if st.session_state.chat_history:
        last_user_text = ""
        for t_item in reversed(st.session_state.chat_history):
            if t_item.get("role") == "user":
                last_user_text = t_item.get("content", "")
                break
        diag_lang_mode = detect_reply_language(lang, last_user_text)

        with st.container(key="am_feature_check_results"):
            feature_heading("3", "Check results", "Possible causes, not a confirmed fault. Get an inspection before replacing parts.")
            render_diagnosis_answer(st.session_state.chat_history, image_answer)

        if not image_answer and not st.session_state.escalate_needed:
            with st.expander("Illustrated explanation"):
                render_visual_repair_diagram(st.session_state.last_visual_category, lang_mode=diag_lang_mode)
        b_c1, b_c2 = st.columns(2)
        with b_c1:
            if st.button("Start a new check", icon=":material/restart_alt:", key="result_new_check", use_container_width=True):
                st.session_state.chat_history = []
                st.session_state.escalate_needed = False
                st.rerun()
        with b_c2:
            if st.button("Find a nearby workshop", icon=":material/location_on:", key="result_find_workshop", type="primary", use_container_width=True):
                st.session_state.page = "3. Find Mechanics & Map"
                st.rerun()



# ==============================================================================
# 12. PAGE 3: PROFESSIONAL LOCATION SETUP + STRICT NEARBY SHOPS ONLY
# ==============================================================================

def render_live_gps_setup_box() -> None:
    gps_html = """
    <style>
      body { margin:0; background:#28354a; color:#eff6ff; }
      .gps-note { color:#e6f4ff; font-size:15px; line-height:1.4; }
    </style>
    <div style="font-family:system-ui,sans-serif;padding:4px;">
      <button id="gpsBtn" type="button" onclick="requestBrowserGPS()" style="
        background:#3c6175;color:#f7fbff;border:1px solid #8caebd;border-radius:10px;
        padding: 10px 16px; font-weight: 700; font-size: 15px; cursor: pointer;
        box-shadow: 0 2px 8px rgba(0,77,64,0.18);">
        📍 Detect Current GPS
      </button>
      <div id="gpsStatus" class="gps-note" style="margin-top:7px;font-weight:700;" aria-live="polite"></div>
      <div id="gpsActionArea" class="gps-note" style="margin-top:4px;"></div>
    </div>
    <script>
    function setUrlCoords(lat, lon) {
      let updated = false;
      try {
        const u = new URL(window.parent.location.href);
        u.searchParams.set("gps_lat", lat);
        u.searchParams.set("gps_lon", lon);
        window.parent.history.replaceState({}, "", u.toString());
        updated = true;
      } catch (e) {}

      const box = document.getElementById("gpsActionArea");
      if (box) {
        box.innerHTML =
          'GPS: <b>' + lat + ', ' + lon + '</b> — ' +
          (updated ? 'click <b>Sync Detected GPS</b> below.' :
          'If the app URL did not update, use the manual coordinate fields below.');
      }
    }

    function requestBrowserGPS() {
      const status = document.getElementById("gpsStatus");
      if (!navigator.geolocation) {
        status.innerText = "Browser GPS unsupported. Use Quick Area or Coordinates below.";
        return;
      }
      status.innerText = "Detecting your live location...";
      navigator.geolocation.getCurrentPosition(
        function(pos) {
          const lat = pos.coords.latitude.toFixed(6);
          const lon = pos.coords.longitude.toFixed(6);
          status.innerText = "GPS detected: " + lat + ", " + lon;
          setUrlCoords(lat, lon);
        },
        function(err) {
          status.innerText = err.code === 1
            ? "Location access was blocked. Allow location in your browser, or search by place."
            : "Could not get your location. Turn on phone Location or search by place.";
        },
        { enableHighAccuracy: false, timeout: 15000, maximumAge: 60000 }
      );
    }
    </script>
    """
    components.html(gps_html, height=136)


def select_workshop_origin(point: Tuple[float, float], label: str, radius: float) -> None:
    st.session_state.user_gps = point
    st.session_state.gps_label = label
    st.session_state.nearby_radius_km = radius
    # An old browser coordinate must not override a newly selected place.
    for param in ("gps_lat", "gps_lon"):
        if param in st.query_params:
            del st.query_params[param]


def render_pakistan_place_picker() -> None:
    st.markdown("#### Search Pakistan")
    options = (5.0, 10.0, 15.0, 25.0)
    with st.form("pakistan_place_search"):
        a, b = st.columns([3, 1])
        query = a.text_input("City, town or landmark", placeholder="e.g., Abbottabad or Mithi", max_chars=90,
                             help="A district or village also works. An exact home address is not needed.")
        radius = b.selectbox("Search radius", options, index=options.index(float(st.session_state.nearby_radius_km)),
                             format_func=lambda km: f"{km:g} km", key="country_search_radius")
        submit = st.form_submit_button("Search places", type="primary")
    if submit:
        st.session_state.pk_place_matches = ()
        st.session_state.pk_place_radius = radius
        if len(query.strip()) < 2:
            st.info("Enter at least two characters to search.")
        else:
            try:
                with st.spinner("Searching place names…"):
                    st.session_state.pk_place_matches = search_places(query)
                if not st.session_state.pk_place_matches:
                    st.info("No matching place found. Try another spelling, a nearby town, GPS, or coordinates.")
            except OSError:
                logger.warning("Pakistan place index is not available")
                st.warning("Place search is unavailable. GPS and manual coordinates still work.")

    matches = st.session_state.get("pk_place_matches", ())
    if matches:
        key = "pk_selected_" + "_".join(p.ident for p in matches)
        selected = st.selectbox("Choose a matching place", matches, format_func=lambda place: place.label, key=key)
        if st.button("Find workshops here", type="primary", key="confirm_pk_place"):
            select_workshop_origin((selected.lat, selected.lon), selected.label.rsplit(" (", 1)[0],
                                   st.session_state.pk_place_radius)
            st.rerun()

def render_map_data_credits() -> None:
    with st.expander("Map data credits"):
        st.markdown(
            "Place-search index: [GeoNames](https://www.geonames.org/) "
            "([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), "
            "adapted into a searchable Pakistan index."
        )


def render_mechanics_and_map() -> None:
    if st.session_state.demo_mode:
        st.title("Find a workshop")
        st.caption("Sample location: Johar Town, Lahore. These listings are fictional.")
        radius = st.select_slider("Search radius (km)", [5, 10, 15, 25], value=5)
        for name, km in (("Sample workshop A", 2.4), ("Sample workshop B", 8.1)):
            if km <= radius:
                with st.container(border=True):
                    st.subheader(name)
                    st.caption(f"{km:g} km away · Demo listing · No contact or directions")
        return

    section_header("Find a workshop", "03 / Workshop finder", "Search by place or use your current GPS. Nearby results appear under the map.")

    g_left, g_right = st.columns([1.65, 1.35])
    with g_left, st.container(key="am_feature_place"):
        render_pakistan_place_picker()
    with g_right, st.container(key="am_feature_gps"):
        feature_heading("GPS", "Use current location", "Turn on Location, tap Detect Current GPS, then allow access. When coordinates appear, tap Sync detected GPS.")
        render_live_gps_setup_box()
        if st.button("Sync detected GPS", key="btn_sync_gps", use_container_width=True):
            try:
                qp = st.query_params
                if "gps_lat" in qp and "gps_lon" in qp:
                    point = parse_coordinates(qp["gps_lat"], qp["gps_lon"])
                    select_workshop_origin(point, "Browser GPS", st.session_state.nearby_radius_km)
                    st.rerun()
                else:
                    st.info("First detect GPS. If it does not appear here, search by town or enter coordinates.")
            except ValueError:
                st.warning("The browser did not return valid coordinates.")
    with st.container(key="am_feature_manual"):
        with st.expander("Other options: suggested cities or manual coordinates"):
            with st.form("quick_location_form", clear_on_submit=False):
                q_area = st.selectbox("Suggested cities (optional)", list(QUICK_AREAS_PK.keys()), index=0)
                mc1, mc2, mc3 = st.columns(3)
                m_lat = mc1.text_input("Latitude", key="man_lat_v3")
                m_lon = mc2.text_input("Longitude", key="man_lon_v3")
                ranges = [5.0, 10.0, 15.0, 25.0]
                rad_km = mc3.selectbox("Nearby range", ranges,
                                      index=ranges.index(float(st.session_state.nearby_radius_km)),
                                      format_func=lambda x: f"{x:g} km")
                set_loc_btn = st.form_submit_button("Update workshop search", use_container_width=True)

            if set_loc_btn:
                try:
                    if q_area != "Select Quick Area...":
                        qlat, qlon, qname = QUICK_AREAS_PK[q_area]
                        select_workshop_origin((qlat, qlon), qname, rad_km)
                    else:
                        select_workshop_origin(parse_coordinates(m_lat, m_lon), "Custom coordinates", rad_km)
                    st.rerun()
                except ValueError:
                    st.error("Enter a latitude from −90 to 90 and longitude from −180 to 180.")


    with st.container(key="am_feature_location_status"):
        if st.session_state.user_gps:
            status_col, reset_col = st.columns([4, 1])
            with status_col:
                label = escape(st.session_state.gps_label or "Current location")
                radius_copy = f"{float(st.session_state.nearby_radius_km):g} km"
                st.markdown(
                    f'<div class="am-location-chip"><span class="am-chip-icon" aria-hidden="true">⌖</span>'
                    f'<strong>{label}</strong><span class="am-chip-radius">{radius_copy} radius</span></div>',
                    unsafe_allow_html=True,
                )
            with reset_col:
                if st.button("Reset location", key="btn_clear_loc", use_container_width=True):
                    st.session_state.user_gps = None
                    st.session_state.gps_label = ""
                    for param in ("gps_lat", "gps_lon"):
                        if param in st.query_params:
                            del st.query_params[param]
                    st.rerun()
        else:
            st.markdown(
                '<div class="am-location-chip"><span class="am-chip-icon" aria-hidden="true">⌖</span>'
                '<strong>No location selected</strong></div>',
                unsafe_allow_html=True,
            )

    if not st.session_state.user_gps:
        st.info("Choose a place or share your location to see real workshop listings inside the app.")
        return

    lat_u, lon_u = st.session_state.user_gps
    place_label = st.session_state.gps_label or "Selected location"
    max_km = float(st.session_state.nearby_radius_km)
    radius_m = int(max_km * 1000)

    with st.spinner(f"Finding mapped workshops within {max_km:g} km…"):
        live_osm_shops = fetch_free_osm_nearby_mechanics(lat_u, lon_u, radius_m=radius_m)
    snapshot_date, saved_shops = ("", [])
    if live_osm_shops is None:
        snapshot_date, saved_shops = saved_workshops_near(lat_u, lon_u, max_km)
    result_source = live_osm_shops if live_osm_shops is not None else saved_shops
    shops_to_show = sorted(
        (shop for shop in result_source if shop.get("distance_km", float("inf")) <= max_km),
        key=lambda shop: shop["distance_km"],
    )

    with st.container(key="am_feature_map"):
        st.markdown("### Search area map")
        st.text(place_label)
        map_rows = [{"lat": lat_u, "lon": lon_u, "color": "#2463a6"}]
        map_rows.extend({"lat": shop["lat"], "lon": shop["lon"], "color": "#0c806d"} for shop in shops_to_show)
        st.map(pd.DataFrame(map_rows), latitude="lat", longitude="lon", color="color",
               zoom=12 if max_km <= 5 else 11 if max_km <= 10 else 10, height=340)
        st.caption("Blue: search location · Green: mapped workshops and tyre shops")

    with st.container(key="am_feature_workshop_notices"):
        st.markdown("### Nearby workshops")
        if live_osm_shops is None:
            if shops_to_show:
                st.warning(f"The live OpenStreetMap data service is unavailable. Showing saved map listings from {snapshot_date}; contact details are not shown.")
            elif snapshot_date:
                st.warning(f"The live OpenStreetMap data service is unavailable. No saved listings within {max_km:g} km (snapshot: {snapshot_date}). Try a larger radius.")
            else:
                st.warning("The OpenStreetMap data service is unavailable right now. The map shows your search location only.")
            st.button("Retry live search", key="retry_workshop_data")
        elif not shops_to_show:
            st.info(f"No workshops are mapped within {max_km:g} km of this point. Try a larger search radius.")
        if shops_to_show:
            count = len(shops_to_show)
            st.caption(f"{count} mapped {'result' if count == 1 else 'results'} within {max_km:g} km · nearest first · straight-line distances")
            st.markdown(
                "Source: [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright). "
                "Listings are not verified. Confirm services and availability before travelling."
            )

    total = len(shops_to_show)
    if total > 15 and not st.checkbox(f"Show all {total} results", key="workshop_show_all"):
        shops_to_show = shops_to_show[:15]
        # The checkbox already shows the full result count; keep the cards uncluttered.

    last_issue = ""
    for msg in reversed(st.session_state.chat_history):
        if msg.get("role") == "user":
            last_issue = msg.get("content", "")
            break

    for idx, s in enumerate(shops_to_show):
        with st.container(key=f"am_feature_workshop_{idx}"):
            sample = s.get("directory_sample", False)
            c_det, c_act = st.columns([2, 1])
            with c_det:
                st.subheader(str(s["name"]))
                dist = f"{s['distance_km']:.1f} km · " if "distance_km" in s else ""
                st.caption(dist + ("Unverified directory listing" if sample else "Saved OpenStreetMap listing" if s.get("offline_osm") else "OpenStreetMap listing"))
                area_parts = dict.fromkeys(value for value in (s.get("city"), s.get("area")) if value)
                if area_parts:
                    st.text(" · ".join(area_parts))
                st.text(", ".join(s["services"]))
                listed_hours = s.get("availability")
                st.caption(f"Listed hours: {listed_hours}" if listed_hours and listed_hours != "Hours not listed"
                           else "Hours not listed")
            with c_act:
                if sample:
                    st.caption("Contact and hours not verified.")
                    continue
                raw_phone = str(s.get("phone") or "")
                phone = re.sub(r"[\s().-]", "", raw_phone)
                if re.fullmatch(r"\+?\d{7,15}", phone):
                    st.link_button("Call workshop", url=f"tel:{phone}", type="primary", use_container_width=True)
                else:
                    st.caption("Phone not included in saved listing" if s.get("offline_osm") else "Phone number not listed")
                whatsapp = str(s.get("whatsapp") or "")
                if re.fullmatch(r"(?:03\d{9}|923\d{9})", whatsapp):
                    render_whatsapp_contact(
                        s, whatsapp, st.session_state.vehicle_type, str(last_issue or ""),
                        st.session_state.user_gps, st.session_state.gps_label,
                        key_prefix=f"contact_{idx}_{s.get('id', 'mapped')}",
                    )
                st.link_button("Get directions", url=build_google_maps_directions_url(
                    s["lat"], s["lon"], st.session_state.user_gps, place_label,
                ), use_container_width=True)

    if not shops_to_show:
        with st.expander("Optional: try an external map"):
            st.link_button("Search on Google Maps",
                           url=build_google_maps_free_nearby_search((lat_u, lon_u), place_label))


# ==============================================================================
# 13. MAIN ENTRYPOINT
# ==============================================================================

def main(*, demo_only: bool = False) -> None:
    st.set_page_config(
        page_title="Asaan Mechanic's | Roadside help",
        page_icon=BRAND_MARK_SVG,
        layout="wide",
    )
    init_state()
    restore_managed_session()
    if demo_only:
        st.session_state.demo_mode = True
    inject_css()
    inject_desktop_styles()

    if not (st.session_state.is_authenticated or st.session_state.demo_mode):
        render_signin_screen()
        render_project_footer()
        return

    if st.session_state.demo_mode:
        st.markdown('<div class="demo-label"><strong>Demo mode:</strong> Sample data only. Not for real roadside emergencies.</div>', unsafe_allow_html=True)
        if not demo_only and st.button("Exit demo", key="exit_demo"):
            st.session_state.demo_mode = False
            st.session_state.chat_history = []
            st.session_state.page = "1. Home"
            st.rerun()
    else:
        render_sidebar()
    render_top_nav()

    current_page = st.session_state.page
    if current_page == "1. Home":
        render_home()
    elif current_page == "2. AI Vehicle Diagnosis":
        render_diagnosis()
    else:
        render_mechanics_and_map()
        if not st.session_state.demo_mode:
            render_map_data_credits()

    render_project_footer()


if __name__ == "__main__":
    main()
