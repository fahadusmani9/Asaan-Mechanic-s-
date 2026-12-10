"""
Asaan Mechanic's — AI-First Vehicle Troubleshooting & Mechanic Discovery Platform
Simple, Mobile-First, Executive UI with Interactive Workshop Map & Directions.
"""

import os
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote_plus

import pandas as pd
import streamlit as st
from groq import Groq


# ==============================================================================
# 1. TEAM CREDITS & DEMO DATA (EXACT CREDITS; CLEARLY LABELLED DEMO DATA)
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

LANGUAGES = ["English", "Roman Urdu", "Urdu (اردو)"]

FUEL_TYPES = ["Not specified", "Petrol", "Diesel", "CNG", "Hybrid", "Electric"]

# Clearly labelled fictional sample/demo workshops with approximate area coordinates
# for interactive map visualization and Google Maps directions testing ONLY.
DEMO_MECHANICS: List[Dict[str, Any]] = [
    {
        "id": "DEMO-101",
        "name": "[DEMO] Tariq Auto & EFI Works",
        "city": "Lahore",
        "area": "Johar Town (Near Expo Centre)",
        "lat": 31.4697,
        "lon": 74.2728,
        "vehicle_types": ["Car"],
        "services": ["Engine Diagnostics", "Overheating & Cooling", "Battery & Electrical", "Brakes"],
        "experience_years": 11,
        "hours": "09:00 AM – 09:00 PM (Demo)",
        "availability": "Available Now (Demo)",
        "verified_badge": "Unverified Demo Record",
        "phone": "DEMO — Not a real number",
        "rating_label": "4.6 ★ (18 Demo Reviews)",
        "notes": "Demo workshop record for Car EFI, cooling, and brake checks.",
    },
    {
        "id": "DEMO-102",
        "name": "[DEMO] Bilal Bike & Tune-Up Point",
        "city": "Lahore",
        "area": "Model Town Link Road",
        "lat": 31.4838,
        "lon": 74.3258,
        "vehicle_types": ["Motorcycle / Bike"],
        "services": ["Starting & Ignition", "Tyre Puncture & Wheel", "Carburetor / Fuel", "Chain & Brakes"],
        "experience_years": 7,
        "hours": "08:30 AM – 10:00 PM (Demo)",
        "availability": "Available Now (Demo)",
        "verified_badge": "Unverified Demo Record",
        "phone": "DEMO — Not a real number",
        "rating_label": "4.5 ★ (12 Demo Reviews)",
        "notes": "Demo motorcycle mechanic profile for ignition, tyre, and tune-up testing.",
    },
    {
        "id": "DEMO-103",
        "name": "[DEMO] National Highway Heavy Diesel & Brake Care",
        "city": "Islamabad / Rawalpindi",
        "area": "GT Road / Tarnol",
        "lat": 33.6492,
        "lon": 72.9056,
        "vehicle_types": ["Truck", "Bus"],
        "services": ["Air Brakes", "Engine & Smoke Check", "Overheating & Cooling", "Roadside Breakdown"],
        "experience_years": 14,
        "hours": "24 Hours (Demo)",
        "availability": "Available Now (Demo)",
        "verified_badge": "Unverified Demo Record",
        "phone": "DEMO — Not a real number",
        "rating_label": "4.7 ★ (24 Demo Reviews)",
        "notes": "Demo heavy-vehicle workshop profile for Truck & Bus escalation testing.",
    },
    {
        "id": "DEMO-104",
        "name": "[DEMO] Shahrah-e-Faisal Auto Care",
        "city": "Karachi",
        "area": "PECHS / Shahrah-e-Faisal",
        "lat": 24.8607,
        "lon": 67.0642,
        "vehicle_types": ["Car", "Motorcycle / Bike"],
        "services": ["Battery & Electrical", "Brakes", "AC & Cooling", "General Inspection"],
        "experience_years": 9,
        "hours": "10:00 AM – 08:30 PM (Demo)",
        "availability": "Busy / Short Queue (Demo)",
        "verified_badge": "Unverified Demo Record",
        "phone": "DEMO — Not a real number",
        "rating_label": "4.4 ★ (15 Demo Reviews)",
        "notes": "Demo workshop record in Karachi for city filter & map directions testing.",
    },
    {
        "id": "DEMO-105",
        "name": "[DEMO] Canal Road Quick Tyre & Battery Support",
        "city": "Lahore",
        "area": "Canal Road / Thokar Niaz Baig",
        "lat": 31.4715,
        "lon": 74.2421,
        "vehicle_types": ["Car", "Motorcycle / Bike", "Truck"],
        "services": ["Tyre Puncture & Wheel", "Battery & Electrical", "Roadside Breakdown"],
        "experience_years": 8,
        "hours": "07:00 AM – 11:00 PM (Demo)",
        "availability": "Available Now (Demo)",
        "verified_badge": "Unverified Demo Record",
        "phone": "DEMO — Not a real number",
        "rating_label": "4.5 ★ (21 Demo Reviews)",
        "notes": "Demo roadside support entry for battery jump-start and puncture testing.",
    },
]

ONE_CLICK_EXAMPLES = [
    {
        "label": "Engine cranks, won't start",
        "prompt": "My vehicle engine cranks when I turn the key, but it is not starting.",
    },
    {
        "label": "Overheating in traffic",
        "prompt": "Temperature needle goes high and vehicle starts overheating in slow traffic.",
    },
    {
        "label": "Bike click sound (Roman Urdu)",
        "prompt": "Subah bike start karte waqt click ki awaaz aati hai lekin engine start nahi hota.",
    },
    {
        "label": "Soft brakes & burning smell",
        "prompt": "Brake pedal feels very soft/low and I smell burning fluid near the wheel.",
    },
]


# ==============================================================================
# 2. AI SYSTEM PROMPT & GROQ HELPERS
# ==============================================================================

SYSTEM_PROMPT = """You are Asaan Mechanic's AI Vehicle Assistant for Pakistan.
You help owners of Cars, Motorcycles/Bikes, Trucks, and Buses troubleshoot vehicle issues in English, Urdu, or Roman Urdu.

CORE RULES:
1. AI FIRST, MECHANIC SECOND:
   - Do NOT force a mechanic on the first message when helpful preliminary guidance can be given first.
   - Ask 1 to 2 simple, focused follow-up questions at a time rather than guessing from a vague sentence.
   - Use provided vehicle details (vehicle type, make/model/year, fuel type) and ask symptom-specific questions.
2. CLEAR, BEGINNER-FRIENDLY STRUCTURE:
   - Keep responses well-organized, calm, and easy for a regular driver/rider to understand.
   - Distinguish possible causes from confirmed facts.
   - Suggest only safe, low-risk checks when appropriate.
   - Clearly treat output as preliminary AI guidance, not a confirmed diagnosis or physical inspection.
3. URGENT SAFETY FIRST:
   - Never delay urgent safety advice while asking questions.
   - For brake failure, steering failure, fire/smoke, fuel leak, severe overheating, or stopping in dangerous traffic: immediately advise moving to a safe spot away from traffic if safe, turning on hazard lights if safe, not driving if unsafe, and escalating to a mechanic/roadside help.
   - NEVER advise going under a vehicle held only by a jack, touching live electrical parts, opening a hot radiator cap, or doing risky repairs in traffic.
4. ESCALATION SIGNAL:
   - If the issue stays unclear after follow-up questions, involves serious/dangerous symptoms, or clearly requires physical inspection, recommend checking nearby mechanics ("Find Mechanics & Map") and end your response with the exact tag: [ESCALATE_MECHANIC]
   - Otherwise, do NOT include [ESCALATE_MECHANIC].
5. LANGUAGE:
   - Match the user's selected language (English, Roman Urdu, or Urdu).
"""


def get_api_key() -> Optional[str]:
    """Safely retrieves GROQ_API_KEY from environment or Streamlit Secrets."""
    env_key = os.environ.get("GROQ_API_KEY", "").strip()
    if env_key:
        return env_key
    try:
        secret_key = st.secrets.get("GROQ_API_KEY", "")
        if isinstance(secret_key, str) and secret_key.strip():
            return secret_key.strip()
    except Exception:
        pass
    return None


def call_groq_assistant(
    history: List[Dict[str, str]],
    user_message: str,
    vehicle_type: str,
    make_model_year: str,
    fuel_type: str,
    language: str,
) -> Tuple[str, bool]:
    """Queries Groq API and returns clean preliminary guidance + escalation boolean."""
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

    try:
        client = Groq(api_key=api_key)
        resp = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages_payload,
            temperature=0.35,
            max_tokens=700,
        )
        raw_reply = (resp.choices[0].message.content or "").strip()
    except Exception as exc:
        return (
            f"**Temporary Connection Issue:** Could not reach the AI service ({exc}). "
            "Please try again or check **Find Mechanics & Map** if you need immediate help.",
            True,
        )

    escalate_flag = "[ESCALATE_MECHANIC]" in raw_reply
    clean_reply = raw_reply.replace("[ESCALATE_MECHANIC]", "").strip()

    disclaimer = (
        "\n\n---\n*Preliminary AI guidance only — not a confirmed diagnosis, "
        "repair guarantee, or physical inspection.*"
    )
    if disclaimer.strip() not in clean_reply:
        clean_reply = f"{clean_reply}{disclaimer}"

    return clean_reply, escalate_flag


def build_google_maps_directions_url(
    shop_lat: float,
    shop_lon: float,
    origin_text: str = "",
) -> str:
    """Builds a standard Google Maps directions URL using coordinates (no paid API key required)."""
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
    """Builds a Google Maps pin view URL for inspecting the area on Google Maps."""
    return f"https://www.google.com/maps/search/?api=1&query={shop_lat},{shop_lon}"


# ==============================================================================
# 3. SESSION STATE & STYLING
# ==============================================================================

def init_state() -> None:
    defaults: Dict[str, Any] = {
        "page": "1. Home",
        "vehicle_type": "Car",
        "language": "English",
        "make_model": "",
        "fuel_type": "Not specified",
        "chat_history": [],
        "escalate_needed": False,
        "selected_shop_id": "DEMO-101",
        "demo_bookings": [],
        "saved_vehicles": [
            {"name": "My Car (Demo)", "type": "Car", "model": "Suzuki Alto 2021", "fuel": "Petrol"}
        ],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

    if not isinstance(st.session_state.saved_vehicles, list):
        st.session_state.saved_vehicles = defaults["saved_vehicles"]

    if st.session_state.vehicle_type not in VEHICLE_TYPES:
        st.session_state.vehicle_type = "Car"
    if st.session_state.language not in LANGUAGES:
        st.session_state.language = "English"
    if st.session_state.fuel_type not in FUEL_TYPES:
        st.session_state.fuel_type = "Not specified"


def inject_css() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #f4f8fc;
        }
        .block-container {
            max-width: 1080px;
            padding-top: 1.4rem;
            padding-bottom: 2.5rem;
        }
        .hero-card {
            background: linear-gradient(135deg, #0b3c78 0%, #1565c0 60%, #1e88e5 100%);
            color: #ffffff;
            padding: 28px 30px;
            border-radius: 16px;
            margin-bottom: 18px;
            box-shadow: 0 8px 24px rgba(11, 60, 120, 0.18);
        }
        .hero-badge {
            display: inline-block;
            background: rgba(255, 255, 255, 0.18);
            color: #ffffff;
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.82rem;
            font-weight: 600;
            margin-bottom: 10px;
        }
        .hero-card h1 {
            margin: 0 0 6px 0;
            font-size: 2.15rem;
            font-weight: 800;
            color: #ffffff;
        }
        .hero-tagline {
            font-size: 1.12rem;
            font-weight: 500;
            color: #dbeeff;
            margin-bottom: 12px;
        }
        .hero-sub {
            margin: 0;
            font-size: 0.98rem;
            color: #f2f8ff;
            line-height: 1.55;
        }
        .guide-step {
            background: #ffffff;
            border: 1px solid #d6e6f7;
            border-radius: 12px;
            padding: 16px 18px;
            height: 100%;
            box-shadow: 0 2px 8px rgba(15, 76, 129, 0.05);
        }
        .guide-num {
            display: inline-block;
            background: #1565c0;
            color: #ffffff;
            width: 26px;
            height: 26px;
            line-height: 26px;
            text-align: center;
            border-radius: 50%;
            font-weight: 700;
            font-size: 0.85rem;
            margin-bottom: 8px;
        }
        .guide-title {
            font-weight: 700;
            color: #0d3b66;
            font-size: 1.02rem;
            margin-bottom: 4px;
        }
        .guide-text {
            color: #455a64;
            font-size: 0.9rem;
            line-height: 1.45;
            margin: 0;
        }
        .team-card {
            background: #ffffff;
            border: 1px solid #cfe2f7;
            border-top: 4px solid #1565c0;
            border-radius: 12px;
            padding: 18px 20px;
            box-shadow: 0 3px 10px rgba(21, 101, 192, 0.06);
        }
        .team-name {
            font-size: 1.16rem;
            font-weight: 700;
            color: #0b3c78;
            margin-bottom: 4px;
        }
        .team-role {
            font-size: 0.9rem;
            font-weight: 600;
            color: #1565c0;
            margin-bottom: 8px;
        }
        .team-contrib {
            font-size: 0.94rem;
            color: #263238;
            margin: 0;
            line-height: 1.5;
        }
        .urdu-rtl {
            direction: rtl;
            text-align: right;
            font-family: "Noto Nastaliq Urdu", "Jameel Noori Nastaleeq", Tahoma, sans-serif;
            line-height: 1.95;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ==============================================================================
# 4. SIDEBAR (SAFE SESSION STATE ACCESS — NO KeyError ON STALE SESSIONS)
# ==============================================================================

def render_sidebar() -> None:
    with st.sidebar:
        st.markdown("### Asaan Mechanic's")
        st.caption("AI First, Mechanic Second")

        st.divider()
        st.markdown("**My Saved Vehicles (Session)**")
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

        with st.expander("+ Add a Vehicle"):
            v_t = st.selectbox("Type", VEHICLE_TYPES, key="sb_vt")
            v_m = st.text_input("Model / Year", placeholder="e.g., Honda CG 125", key="sb_vm")
            v_f = st.selectbox("Fuel", FUEL_TYPES, key="sb_vf")
            if st.button("Save Vehicle", use_container_width=True):
                if v_m.strip():
                    st.session_state.saved_vehicles.append({
                        "name": v_m.strip(),
                        "type": v_t,
                        "model": v_m.strip(),
                        "fuel": v_f,
                    })
                    st.rerun()

        st.divider()
        st.markdown(f"**Demo Requests ({len(st.session_state.demo_bookings)})**")
        if not st.session_state.demo_bookings:
            st.caption("No demo requests submitted yet.")
        else:
            for bk in st.session_state.demo_bookings[:3]:
                st.info(f"**{bk.get('id', 'DEMO')}** — {bk.get('shop', 'Workshop')}\n\nStatus: `{bk.get('status', 'Submitted')}`")


# ==============================================================================
# 5. PAGE 1: SIMPLE, CLEAR HOME / LANDING PAGE
# ==============================================================================

def render_home() -> None:
    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-badge">Pakistan's AI-First Vehicle Assistant</div>
            <h1>Asaan Mechanic's</h1>
            <div class="hero-tagline">Understand the Problem. Find Help When You Need It.</div>
            <p class="hero-sub">
                Not sure why your car, bike, truck, or bus is acting up? Explain the problem to our AI assistant
                first in <strong>English</strong>, <strong>Roman Urdu</strong>, or <strong>Urdu</strong>—and only
                view nearby workshops on the map when physical inspection or roadside help is actually needed.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns([1.4, 1])
    with c1:
        if st.button("🚗 Start Free AI Vehicle Diagnosis (Step 1)", type="primary", use_container_width=True):
            st.session_state.page = "2. AI Vehicle Diagnosis"
            st.rerun()
    with c2:
        if st.button("🗺️ View Workshops & Map (Demo)", use_container_width=True):
            st.session_state.page = "3. Find Mechanics & Map"
            st.rerun()

    st.markdown("### How It Works — 3 Simple Steps")
    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown(
            """
            <div class="guide-step">
                <div class="guide-num">1</div>
                <div class="guide-title">Pick Vehicle & Language</div>
                <p class="guide-text">Choose Car, Bike, Truck, or Bus and select English, Roman Urdu, or Urdu.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            """
            <div class="guide-step">
                <div class="guide-num">2</div>
                <div class="guide-title">Chat With AI First</div>
                <p class="guide-text">Describe symptoms or tap a common issue. The AI asks 1–2 easy questions and gives safe guidance.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            """
            <div class="guide-step">
                <div class="guide-num">3</div>
                <div class="guide-title">Map & Directions If Needed</div>
                <p class="guide-text">If a mechanic is needed, see workshops on the map and open turn-by-turn directions.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.caption(
        "Note: Preliminary AI guidance is not a confirmed diagnosis or physical inspection. "
        "Workshop listings in this prototype are clearly labelled DEMO sample records."
    )

    st.divider()
    st.markdown("### Created by / Project Team")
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
# 6. PAGE 2: GUIDED AI VEHICLE DIAGNOSIS (SIMPLE & INTUITIVE)
# ==============================================================================

def send_diagnosis_message(text_to_send: str) -> None:
    """Appends user prompt, calls Groq, and updates escalation state."""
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
        language=st.session_state.language,
    )
    st.session_state.chat_history.append({"role": "assistant", "content": reply})
    if esc:
        st.session_state.escalate_needed = True


def render_diagnosis() -> None:
    st.markdown("## AI Vehicle Diagnosis")
    st.caption("Step 1: Select your vehicle • Step 2: Describe the issue • Step 3: Follow AI guidance or view map.")

    col_v, col_l, col_m, col_f = st.columns([1.2, 1.1, 1.4, 1.1])
    with col_v:
        v_choice = st.selectbox(
            "Vehicle Type",
            VEHICLE_TYPES,
            index=VEHICLE_TYPES.index(st.session_state.vehicle_type),
        )
        st.session_state.vehicle_type = v_choice
    with col_l:
        l_choice = st.selectbox(
            "Language",
            LANGUAGES,
            index=LANGUAGES.index(st.session_state.language),
        )
        st.session_state.language = l_choice
    with col_m:
        m_choice = st.text_input(
            "Make / Model (Optional)",
            value=st.session_state.make_model,
            placeholder="e.g., Alto 2021 / CG 125",
        )
        st.session_state.make_model = m_choice
    with col_f:
        f_choice = st.selectbox(
            "Fuel (Optional)",
            FUEL_TYPES,
            index=FUEL_TYPES.index(st.session_state.fuel_type),
        )
        st.session_state.fuel_type = f_choice

    if not st.session_state.chat_history:
        st.info(
            "👇 **Not sure what to write?** Tap one of the common issues below or type your problem in the box at the bottom."
        )
        ex_cols = st.columns(len(ONE_CLICK_EXAMPLES))
        for idx, ex in enumerate(ONE_CLICK_EXAMPLES):
            with ex_cols[idx]:
                if st.button(ex["label"], key=f"ex_btn_{idx}", use_container_width=True):
                    with st.spinner("Analyzing your vehicle issue..."):
                        send_diagnosis_message(ex["prompt"])
                    st.rerun()

    is_urdu = "Urdu (اردو)" in st.session_state.language
    for turn in st.session_state.chat_history:
        with st.chat_message(turn["role"]):
            if is_urdu:
                st.markdown(f'<div class="urdu-rtl">{turn["content"]}</div>', unsafe_allow_html=True)
            else:
                st.markdown(turn["content"])

    if st.session_state.chat_history:
        act_c1, act_c2 = st.columns([1, 1.4])
        with act_c1:
            if st.button("🔄 Start New Vehicle Check", use_container_width=True):
                st.session_state.chat_history = []
                st.session_state.escalate_needed = False
                st.rerun()
        with act_c2:
            if st.button("🗺️ Find Nearby Workshop & Map", use_container_width=True):
                st.session_state.escalate_needed = True
                st.session_state.page = "3. Find Mechanics & Map"
                st.rerun()

    if st.session_state.escalate_needed:
        st.warning(
            "🛠️ **Physical Inspection Recommended:** Based on the symptoms or safety priority, "
            "it is best to have a mechanic inspect the vehicle. Open the map to see locations and directions."
        )
        if st.button("📍 Open Workshop Map & Directions", type="primary", use_container_width=True):
            st.session_state.page = "3. Find Mechanics & Map"
            st.rerun()

    user_msg = st.chat_input("Type what is happening with your vehicle (English, Roman Urdu, or Urdu)...")
    if user_msg:
        with st.spinner("Checking symptoms & preparing next question..."):
            send_diagnosis_message(user_msg)
        st.rerun()


# ==============================================================================
# 7. PAGE 3: FIND MECHANICS + INTERACTIVE MAP + GOOGLE MAPS DIRECTIONS
# ==============================================================================

def render_mechanics_and_map() -> None:
    st.markdown("## Find Mechanics & Workshop Map (Prototype Demo)")
    st.info(
        "**Prototype Notice:** Workshops below are **DEMO** sample listings with approximate area coordinates "
        "so you can test the interactive map and directions flow. No real workshops or live GPS tracking are connected yet."
    )

    f_c1, f_c2, f_c3 = st.columns([1.2, 1.2, 1.6])
    with f_c1:
        city_opt = st.selectbox("City", ["All Cities", "Lahore", "Islamabad / Rawalpindi", "Karachi"])
    with f_c2:
        veh_opt = st.selectbox(
            "Vehicle Category",
            ["All Vehicles"] + VEHICLE_TYPES,
            index=(["All Vehicles"] + VEHICLE_TYPES).index(st.session_state.vehicle_type),
        )
    with f_c3:
        user_origin = st.text_input(
            "Your Starting Area (Optional — for Directions)",
            placeholder="e.g., Thokar Niaz Baig Lahore",
        )

    gps_ok = st.checkbox(
        "Allow browser/device area search (Simulated in prototype — precise location is never shared publicly)"
    )

    filtered: List[Dict[str, Any]] = []
    for m in DEMO_MECHANICS:
        if city_opt != "All Cities" and m["city"] != city_opt:
            continue
        if veh_opt != "All Vehicles" and veh_opt not in m["vehicle_types"]:
            continue
        filtered.append(m)

    if not filtered:
        st.warning("No demo workshops match that filter. Change City to 'All Cities' to see all sample locations.")
        return

    st.markdown("### 🗺️ Workshop Locations Map (Demo Pins)")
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
    st.map(map_df, latitude="lat", longitude="lon", zoom=11 if city_opt != "All Cities" else 5)
    st.caption(
        f"Showing {len(filtered)} demo workshop pin(s) on the map. "
        f"Location permission toggle: {'Enabled (Prototype)' if gps_ok else 'Manual mode'}."
    )

    st.markdown("### 🛠️ Workshop List & Turn-by-Turn Directions")
    for m in filtered:
        with st.container(border=True):
            left_info, right_actions = st.columns([2.4, 1.3])
            with left_info:
                st.markdown(f"#### {m['name']}")
                st.markdown(
                    f"**Area:** {m['city']} — {m['area']}  \n"
                    f"**Vehicles:** {', '.join(m['vehicle_types'])} • **Experience:** {m['experience_years']} yrs  \n"
                    f"**Services:** {', '.join(m['services'])}  \n"
                    f"**Status:** `{m['availability']}` • `{m['verified_badge']}` • {m['rating_label']}"
                )
                st.caption(f"Hours: {m['hours']} | Contact: {m['phone']}")

            with right_actions:
                directions_url = build_google_maps_directions_url(m["lat"], m["lon"], user_origin)
                pin_url = build_google_maps_view_url(m["lat"], m["lon"])

                st.link_button(
                    "🧭 Get Directions (Google Maps)",
                    url=directions_url,
                    type="primary",
                    use_container_width=True,
                )
                st.link_button(
                    "📍 View Pin on Google Maps",
                    url=pin_url,
                    use_container_width=True,
                )
                if st.button("🚨 Request Help (Demo)", key=f"req_{m['id']}", use_container_width=True):
                    st.session_state.selected_shop_id = m["id"]

    st.divider()
    st.markdown("### 🚨 Simulate Roadside / Workshop Request (Consent Required)")
    shop_labels = {m["id"]: f"{m['name']} ({m['city']} — {m['area']})" for m in DEMO_MECHANICS}
    valid_shop_id = (
        st.session_state.selected_shop_id
        if st.session_state.selected_shop_id in shop_labels
        else "DEMO-101"
    )
    chosen_id = st.selectbox(
        "Selected Workshop",
        options=list(shop_labels.keys()),
        format_func=lambda x: shop_labels[x],
        index=list(shop_labels.keys()).index(valid_shop_id),
    )
    st.session_state.selected_shop_id = chosen_id

    req_col1, req_col2 = st.columns(2)
    with req_col1:
        landmark_in = st.text_input("Your Nearest Landmark / Road", placeholder="e.g., Near Doctors Hospital, Johar Town")
    with req_col2:
        issue_in = st.text_input("Short Problem Note", placeholder="e.g., Car overheating, need inspection")

    consent_share = st.checkbox(
        "I am in a safe spot away from traffic and explicitly consent to share my area with this workshop."
    )
    if st.button("Submit Demo Request", type="primary"):
        if not consent_share:
            st.error("Please check the safety & location-sharing consent box first.")
        elif not landmark_in.strip():
            st.error("Please enter your nearest landmark or area.")
        else:
            bk_id = f"DEMO-{len(st.session_state.demo_bookings) + 101}"
            st.session_state.demo_bookings.insert(
                0,
                {
                    "id": bk_id,
                    "shop": shop_labels[chosen_id],
                    "landmark": landmark_in.strip(),
                    "issue": issue_in.strip() or "General check",
                    "status": "Submitted (Demo)",
                    "time": datetime.now().strftime("%H:%M"),
                },
            )
            st.success(
                f"Demo request **{bk_id}** submitted for **{shop_labels[chosen_id]}**! "
                "(Prototype simulation only — no real dispatch occurs.)"
            )


# ==============================================================================
# 8. MAIN ENTRYPOINT
# ==============================================================================

def main() -> None:
    st.set_page_config(
        page_title="Asaan Mechanic's — AI Vehicle Diagnosis & Map",
        page_icon="🚗",
        layout="wide",
    )
    init_state()
    inject_css()
    render_sidebar()

    nav_pages = [
        "1. Home",
        "2. AI Vehicle Diagnosis",
        "3. Find Mechanics & Map",
    ]
    current_page = st.session_state.page if st.session_state.page in nav_pages else "1. Home"
    chosen_page = st.radio(
        "Navigation",
        options=nav_pages,
        index=nav_pages.index(current_page),
        horizontal=True,
        label_visibility="collapsed",
    )
    st.session_state.page = chosen_page

    if chosen_page == "1. Home":
        render_home()
    elif chosen_page == "2. AI Vehicle Diagnosis":
        render_diagnosis()
    else:
        render_mechanics_and_map()


if __name__ == "__main__":
    main()
