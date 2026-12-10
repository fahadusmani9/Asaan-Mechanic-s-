"""
Asaan Mechanic's — AI-First Vehicle Troubleshooting & Mechanic Discovery Platform (Prototype)
Built for Pakistan (Cars, Motorcycles/Bikes, Trucks, Buses) in English, Roman Urdu, and Urdu.
"""

import os
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import streamlit as st
from groq import Groq


# ==============================================================================
# 1. TEAM CREDITS & CONSTANTS (EXACT CREDITS; CLEARLY LABELLED DEMO DATA)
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

LANGUAGES = ["English", "Roman Urdu", "Urdu (اردو)"]

FUEL_TYPES = ["Not specified", "Petrol", "Diesel", "CNG", "Hybrid", "Electric"]

SERVICE_CATEGORIES = [
    "All Services",
    "Engine Diagnostics",
    "Overheating & Cooling",
    "Battery & Electrical",
    "Brakes",
    "Starting & Ignition",
    "Tyre Puncture & Wheel",
    "Carburetor / Fuel",
    "Air Brakes",
    "Engine & Smoke Check",
    "AC & Cooling",
    "Chain & Brakes",
    "Roadside Breakdown",
    "General Inspection",
]

# Clearly labelled fictional sample/demo records for prototyping ONLY.
# Never treat these as real workshops, verified providers, real phone numbers, or live distances.
DEMO_MECHANICS: List[Dict[str, Any]] = [
    {
        "id": "DEMO-101",
        "name": "[DEMO] Tariq Auto & EFI Works",
        "city": "Lahore",
        "area": "Johar Town",
        "vehicle_types": ["Car"],
        "services": ["Engine Diagnostics", "Overheating & Cooling", "Battery & Electrical", "Brakes", "General Inspection"],
        "experience_years": 11,
        "hours": "09:00 AM – 09:00 PM (Demo)",
        "availability": "Available (Demo)",
        "verified_badge": "Unverified Demo Record",
        "phone": "DEMO — Not a real number",
        "rating": 4.6,
        "rating_label": "4.6 ★ (Demo Sample — 18 reviews)",
        "notes": "Sample demo workshop profile for UI & escalation testing.",
    },
    {
        "id": "DEMO-102",
        "name": "[DEMO] Bilal Bike & Tune-Up Point",
        "city": "Lahore",
        "area": "Model Town",
        "vehicle_types": ["Motorcycle / Bike"],
        "services": ["Starting & Ignition", "Tyre Puncture & Wheel", "Carburetor / Fuel", "Chain & Brakes", "Roadside Breakdown"],
        "experience_years": 7,
        "hours": "08:30 AM – 10:00 PM (Demo)",
        "availability": "Available (Demo)",
        "verified_badge": "Unverified Demo Record",
        "phone": "DEMO — Not a real number",
        "rating": 4.5,
        "rating_label": "4.5 ★ (Demo Sample — 12 reviews)",
        "notes": "Sample demo bike mechanic profile for prototyping.",
    },
    {
        "id": "DEMO-103",
        "name": "[DEMO] National Highway Heavy Diesel & Brake Care",
        "city": "Islamabad / Rawalpindi",
        "area": "GT Road / Tarnol",
        "vehicle_types": ["Truck", "Bus"],
        "services": ["Air Brakes", "Engine & Smoke Check", "Overheating & Cooling", "Roadside Breakdown", "General Inspection"],
        "experience_years": 14,
        "hours": "24 Hours (Demo)",
        "availability": "Available (Demo)",
        "verified_badge": "Unverified Demo Record",
        "phone": "DEMO — Not a real number",
        "rating": 4.7,
        "rating_label": "4.7 ★ (Demo Sample — 24 reviews)",
        "notes": "Sample heavy-vehicle demo workshop for escalation flow testing.",
    },
    {
        "id": "DEMO-104",
        "name": "[DEMO] Clifton & Shahrah-e-Faisal Auto Care",
        "city": "Karachi",
        "area": "PECHS / Shahrah-e-Faisal",
        "vehicle_types": ["Car", "Motorcycle / Bike"],
        "services": ["Battery & Electrical", "Brakes", "AC & Cooling", "General Inspection"],
        "experience_years": 9,
        "hours": "10:00 AM – 08:30 PM (Demo)",
        "availability": "Busy / Queue (Demo)",
        "verified_badge": "Unverified Demo Record",
        "phone": "DEMO — Not a real number",
        "rating": 4.4,
        "rating_label": "4.4 ★ (Demo Sample — 15 reviews)",
        "notes": "Sample demo listing in Karachi for manual area filtering tests.",
    },
    {
        "id": "DEMO-105",
        "name": "[DEMO] Canal Road Quick Tyre & Battery Support",
        "city": "Lahore",
        "area": "Canal Road / Thokar Niaz Baig",
        "vehicle_types": ["Car", "Motorcycle / Bike", "Truck"],
        "services": ["Tyre Puncture & Wheel", "Battery & Electrical", "Roadside Breakdown"],
        "experience_years": 8,
        "hours": "07:00 AM – 11:00 PM (Demo)",
        "availability": "Available (Demo)",
        "verified_badge": "Unverified Demo Record",
        "phone": "DEMO — Not a real number",
        "rating": 4.5,
        "rating_label": "4.5 ★ (Demo Sample — 21 reviews)",
        "notes": "Sample demo roadside support unit for prototype testing.",
    },
]

QUICK_SYMPTOM_PROMPTS = {
    "Car — Engine Cranks But Won't Start": (
        "My car engine cranks when I turn the key, but it is not starting. What could be causing this?"
    ),
    "Car — Overheating in Traffic": (
        "My car temperature gauge rises and it starts overheating when stuck in slow city traffic."
    ),
    "Bike — Click Sound, Not Starting": (
        "Subah bike start karte waqt sirf click ki awaaz aati hai lekin engine start nahi hota."
    ),
    "Urgent — Spongy Brakes & Smell": (
        "While driving, my brake pedal feels very soft/spongy and there is a burning smell near the wheel."
    ),
}


# ==============================================================================
# 2. AI SYSTEM PROMPT & GROQ HELPERS
# ==============================================================================

SYSTEM_PROMPT = """You are Asaan Mechanic's AI Vehicle Assistant for Pakistan.
You help owners of Cars, Motorcycles/Bikes, Trucks, and Buses troubleshoot vehicle issues in English, Urdu, or Roman Urdu.

CORE RULES:
1. AI FIRST, MECHANIC SECOND:
   - Do NOT immediately push a mechanic for routine or clear issues when helpful safe guidance can be given first.
   - Ask focused diagnostic follow-up questions (1 to 2 at a time) rather than guessing blindly from a vague statement.
   - Use any provided vehicle details (vehicle type, make/model/year, fuel type) and ask symptom-specific questions (starting/cranking, overheating, battery/electrical, brakes, tyre puncture, unusual noise, smoke, fuel/smell, warning lights, loss of power).
2. HONESTY & PRELIMINARY GUIDANCE:
   - Clearly treat output as preliminary AI guidance, not a confirmed diagnosis, guarantee of repair, or physical inspection.
   - Separate possible causes from confirmed facts.
   - Suggest only safe, low-risk checks when appropriate. If information is insufficient, say so clearly and ask a targeted follow-up question.
3. URGENT SAFETY FIRST:
   - Never delay urgent safety advice while asking questions.
   - For brake failure, steering failure, fire/smoke, fuel leak, severe overheating, or stopping in dangerous traffic: immediately advise moving to a safe spot away from traffic if safe, turning on hazard lights if safe, not driving if unsafe, and escalating to a mechanic/roadside help.
   - NEVER advise going under a vehicle held only by a jack, touching live electrical parts, opening a hot radiator cap, or doing risky repairs in traffic.
4. ESCALATION SIGNAL:
   - If the issue remains unclear after follow-up questions, involves serious/dangerous symptoms, or clearly requires hands-on/physical inspection, explicitly recommend checking nearby mechanics ("Find a Nearby Mechanic") and end your message with the exact tag: [ESCALATE_MECHANIC]
   - Otherwise, do NOT include [ESCALATE_MECHANIC].
5. LANGUAGE:
   - Respond in the user's chosen language preference (English, Roman Urdu, or Urdu), keeping technical terms clear and accessible.
"""


def get_api_key() -> Optional[str]:
    """Safely reads GROQ_API_KEY from environment variables or Streamlit Secrets."""
    env_key = os.environ.get("GROQ_API_KEY", "").strip()
    if env_key:
        return env_key
    try:
        secret_val = st.secrets.get("GROQ_API_KEY", "")
        if isinstance(secret_val, str) and secret_val.strip():
            return secret_val.strip()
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
    """Sends diagnostic conversation to Groq API and parses escalation signals safely."""
    api_key = get_api_key()
    if not api_key:
        fallback_msg = (
            "**Preliminary AI Guidance Notice:** `GROQ_API_KEY` is not configured yet. "
            "In Streamlit Cloud, open **App Settings → Secrets** and add:\n"
            '```toml\nGROQ_API_KEY = "your_groq_api_key_here"\n```\n'
            "Then reboot the app to enable live AI responses.\n\n"
            "**Immediate Safety Reminder:** If you have brake or steering failure, smoke/fire, "
            "a fuel leak, or are stopped in dangerous traffic, move to a safe spot away from traffic "
            "if safe, turn on hazard lights, and do not drive until inspected."
        )
        return fallback_msg, True

    vehicle_context = (
        f"Vehicle Type: {vehicle_type}\n"
        f"Make / Model / Year: {make_model_year.strip() or 'Not specified'}\n"
        f"Fuel Type: {fuel_type}\n"
        f"Preferred Language: {language}"
    )

    messages_payload: List[Dict[str, str]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": f"Current Vehicle Context:\n{vehicle_context}"},
    ]

    for turn in history:
        role = turn.get("role")
        content = turn.get("content", "")
        if role in ("user", "assistant") and content.strip():
            messages_payload.append({
                "role": role,
                "content": content.replace("[ESCALATE_MECHANIC]", "").strip(),
            })

    messages_payload.append({"role": "user", "content": user_message.strip()})

    try:
        client = Groq(api_key=api_key)
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages_payload,
            temperature=0.35,
            max_tokens=750,
        )
        raw_reply = (completion.choices[0].message.content or "").strip()
    except Exception as exc:
        err_msg = (
            f"**AI Connection / Service Error:** Could not complete request ({exc}). "
            "Please check your internet connection or Groq API key/quota and try again.\n\n"
            "*If this is urgent or unsafe to drive, please use **Find Mechanics** or **Roadside Assistance**.*"
        )
        return err_msg, True

    escalate_needed = "[ESCALATE_MECHANIC]" in raw_reply
    clean_reply = raw_reply.replace("[ESCALATE_MECHANIC]", "").strip()

    disclaimer = (
        "\n\n---\n*Preliminary AI guidance only — not a confirmed diagnosis, "
        "repair guarantee, or physical inspection.*"
    )
    if disclaimer.strip() not in clean_reply:
        clean_reply = f"{clean_reply}{disclaimer}"

    return clean_reply, escalate_needed


# ==============================================================================
# 3. SESSION STATE INITIALIZATION
# ==============================================================================

def init_session_state() -> None:
    """Initializes session state containers for the prototype session."""
    defaults: Dict[str, Any] = {
        "nav_page": "Home",
        "chat_messages": [],
        "escalate_recommended": False,
        "selected_vehicle_type": "Car",
        "selected_language": "English",
        "selected_make_model": "",
        "selected_fuel": "Not specified",
        "saved_vehicles": [
            {
                "label": "Sample Vehicle (Session Demo)",
                "type": "Car",
                "make_model": "Suzuki Alto 2021",
                "fuel": "Petrol",
            }
        ],
        "diagnosis_history": [],
        "demo_bookings": [],
        "user_profile": {
            "name": "Guest User (Prototype Session)",
            "city": "Lahore",
            "phone_note": "Not stored in prototype (no production auth connected yet)",
        },
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def archive_current_diagnosis() -> None:
    """Saves the current session chat into in-memory diagnosis history."""
    if not st.session_state.chat_messages:
        return
    first_user_msg = next(
        (m["content"] for m in st.session_state.chat_messages if m["role"] == "user"),
        "Vehicle Check",
    )
    st.session_state.diagnosis_history.insert(
        0,
        {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "vehicle": f"{st.session_state.selected_vehicle_type} ({st.session_state.selected_make_model or 'Unspecified'})",
            "language": st.session_state.selected_language,
            "summary": first_user_msg[:110] + ("..." if len(first_user_msg) > 110 else ""),
            "escalated": st.session_state.escalate_recommended,
            "turns": len(st.session_state.chat_messages),
        },
    )


# ==============================================================================
# 4. CUSTOM CSS (MOBILE-FIRST BLUE & WHITE THEME + URDU RTL SUPPORT)
# ==============================================================================

def inject_custom_css() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #f7fafe;
        }
        .hero-banner {
            background: linear-gradient(135deg, #0d47a1 0%, #1976d2 100%);
            color: #ffffff;
            padding: 24px 28px;
            border-radius: 14px;
            margin-bottom: 16px;
            box-shadow: 0 4px 16px rgba(13, 71, 161, 0.16);
        }
        .hero-banner h1 {
            margin: 0 0 6px 0;
            font-size: 2.05rem;
            color: #ffffff;
        }
        .hero-tagline {
            font-size: 1.08rem;
            font-weight: 600;
            color: #e3f2fd;
            margin-bottom: 10px;
        }
        .hero-desc {
            margin: 0;
            color: #f5f9ff;
            line-height: 1.55;
            font-size: 0.98rem;
        }
        .team-card {
            background: #ffffff;
            border: 1px solid #cfe2f7;
            border-left: 5px solid #1565c0;
            border-radius: 12px;
            padding: 18px 20px;
            margin-bottom: 12px;
            box-shadow: 0 2px 8px rgba(21, 101, 192, 0.06);
        }
        .team-name {
            font-size: 1.18rem;
            font-weight: 700;
            color: #0d3b66;
            margin-bottom: 4px;
        }
        .team-role {
            font-size: 0.93rem;
            font-weight: 600;
            color: #1565c0;
            margin-bottom: 8px;
        }
        .team-contrib {
            font-size: 0.95rem;
            color: #263238;
            margin: 0;
            line-height: 1.5;
        }
        .info-pill {
            background: #e8f2ff;
            border: 1px solid #b6d4fe;
            color: #0c3c78;
            padding: 12px 16px;
            border-radius: 10px;
            font-size: 0.93rem;
            margin-bottom: 12px;
        }
        .urdu-rtl {
            direction: rtl;
            text-align: right;
            font-family: "Noto Nastaliq Urdu", "Jameel Noori Nastaleeq", Tahoma, sans-serif;
            line-height: 1.9;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ==============================================================================
# 5. PAGE RENDERERS
# ==============================================================================

def render_home_page() -> None:
    st.markdown(
        """
        <div class="hero-banner">
            <h1>Asaan Mechanic's</h1>
            <div class="hero-tagline">Understand the Problem. Find Help When You Need It.</div>
            <p class="hero-desc">
                An AI-first vehicle troubleshooting platform for Pakistan supporting
                <strong>Cars</strong>, <strong>Motorcycles / Bikes</strong>, <strong>Trucks</strong>, and
                <strong>Buses</strong> in English, Roman Urdu, and Urdu. Explain your problem to the AI
                first—and only search for a nearby mechanic when physical inspection or roadside help is needed.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c_cta1, c_cta2, c_cta3 = st.columns([2, 2, 1.5])
    with c_cta1:
        if st.button("🚗 Diagnose My Vehicle", type="primary", use_container_width=True):
            st.session_state.nav_page = "AI Vehicle Diagnosis"
            st.rerun()
    with c_cta2:
        if st.button("🛠️ Find Mechanics (Demo Listings)", use_container_width=True):
            st.session_state.nav_page = "Find Mechanics"
            st.rerun()
    with c_cta3:
        if st.button("🚨 Roadside Help (Demo)", use_container_width=True):
            st.session_state.nav_page = "Roadside Assistance"
            st.rerun()

    st.markdown("### How Asaan Mechanic's Works (AI First, Mechanic Second)")
    step1, step2, step3, step4 = st.columns(4)
    with step1:
        st.markdown("**1. Choose Vehicle**\nSelect Car, Bike, Truck, or Bus and pick English, Roman Urdu, or Urdu.")
    with step2:
        st.markdown("**2. Describe Symptoms**\nExplain what happened. The AI asks focused follow-up questions first.")
    with step3:
        st.markdown("**3. Preliminary Guidance**\nGet possible causes, safe checks, and urgent safety warnings.")
    with step4:
        st.markdown("**4. Escalate When Needed**\nConnect with nearby mechanics only when inspection or help is needed.")

    st.markdown(
        """
        <div class="info-pill">
            <strong>Honest Prototype & Safety Notice:</strong> Preliminary AI guidance is not a confirmed diagnosis,
            repair guarantee, or physical inspection. Always move away from moving traffic if safe before checking a vehicle.
            All mechanic workshops shown in this prototype are clearly labelled <strong>DEMO</strong> records.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()
    st.markdown("## Created by / Project Team")
    col_t1, col_t2 = st.columns(2)
    with col_t1:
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
    with col_t2:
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


def render_ai_diagnosis_page() -> None:
    st.header("AI Vehicle Diagnosis")
    st.caption(
        "Preliminary AI guidance only — not a substitute for a qualified mechanic. "
        "Start by describing your vehicle issue; the AI will ask relevant follow-up questions."
    )

    left_col, right_col = st.columns([1.05, 2.15])

    with left_col:
        st.subheader("Vehicle & Language")

        saved_labels = ["Custom / Enter Below"] + [
            f"{v['label']} — {v['type']} ({v['make_model']})" for v in st.session_state.saved_vehicles
        ]
        chosen_saved = st.selectbox("Quick Fill from Saved Vehicles", saved_labels)
        if chosen_saved != "Custom / Enter Below":
            idx = saved_labels.index(chosen_saved) - 1
            v_item = st.session_state.saved_vehicles[idx]
            st.session_state.selected_vehicle_type = v_item["type"]
            st.session_state.selected_make_model = v_item["make_model"]
            st.session_state.selected_fuel = v_item["fuel"]

        v_type = st.selectbox(
            "Vehicle Type",
            VEHICLE_TYPES,
            index=VEHICLE_TYPES.index(st.session_state.selected_vehicle_type),
        )
        st.session_state.selected_vehicle_type = v_type

        lang = st.selectbox(
            "Preferred Language",
            LANGUAGES,
            index=LANGUAGES.index(st.session_state.selected_language),
        )
        st.session_state.selected_language = lang

        make_model = st.text_input(
            "Make / Model / Year (Optional)",
            value=st.session_state.selected_make_model,
            placeholder="e.g., Suzuki Alto 2021, Honda CD 70, Hino Truck",
        )
        st.session_state.selected_make_model = make_model

        fuel = st.selectbox(
            "Fuel Type (Optional)",
            FUEL_TYPES,
            index=FUEL_TYPES.index(st.session_state.selected_fuel),
        )
        st.session_state.selected_fuel = fuel

        if "Urdu (اردو)" in lang:
            st.markdown(
                '<div class="urdu-rtl">اردو منتخب ہے — آپ اردو میں اپنی گاڑی یا بائیک کا مسئلہ بیان کر سکتے ہیں۔</div>',
                unsafe_allow_html=True,
            )

        st.divider()
        st.markdown("**Sample Test Prompts (One-Click Fill):**")
        sample_choice = st.selectbox("Choose a test scenario", list(QUICK_SYMPTOM_PROMPTS.keys()))
        if st.button("Run Selected Sample Prompt", use_container_width=True):
            sample_text = QUICK_SYMPTOM_PROMPTS[sample_choice]
            st.session_state.chat_messages.append({"role": "user", "content": sample_text})
            reply, esc = call_groq_assistant(
                st.session_state.chat_messages[:-1],
                sample_text,
                v_type,
                make_model,
                fuel,
                lang,
            )
            st.session_state.chat_messages.append({"role": "assistant", "content": reply})
            if esc:
                st.session_state.escalate_recommended = True
            st.rerun()

        b1, b2 = st.columns(2)
        with b1:
            if st.button("Save & New Chat", use_container_width=True):
                archive_current_diagnosis()
                st.session_state.chat_messages = []
                st.session_state.escalate_recommended = False
                st.rerun()
        with b2:
            if st.button("Find Mechanic", use_container_width=True):
                st.session_state.escalate_recommended = True
                st.session_state.nav_page = "Find Mechanics"
                st.rerun()

    with right_col:
        is_urdu = "Urdu (اردو)" in st.session_state.selected_language

        if not st.session_state.chat_messages:
            st.info(
                "Describe your vehicle problem in plain language below (English, Roman Urdu, or Urdu). "
                "For example: *'My car overheats after 15 minutes in traffic'* or *'Bike kick/self se start nahi ho rahi'*."
            )

        for msg in st.session_state.chat_messages:
            with st.chat_message(msg["role"]):
                if is_urdu:
                    st.markdown(f'<div class="urdu-rtl">{msg["content"]}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(msg["content"])

        user_prompt = st.chat_input(
            "Type your vehicle symptoms or answer the AI's follow-up question..."
        )
        if user_prompt:
            st.session_state.chat_messages.append({"role": "user", "content": user_prompt})
            with st.chat_message("user"):
                if is_urdu:
                    st.markdown(f'<div class="urdu-rtl">{user_prompt}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(user_prompt)

            with st.spinner("Analyzing symptoms & preparing follow-up guidance..."):
                ai_reply, should_escalate = call_groq_assistant(
                    st.session_state.chat_messages[:-1],
                    user_prompt,
                    v_type,
                    make_model,
                    fuel,
                    lang,
                )

            st.session_state.chat_messages.append({"role": "assistant", "content": ai_reply})
            if should_escalate:
                st.session_state.escalate_recommended = True

            with st.chat_message("assistant"):
                if is_urdu:
                    st.markdown(f'<div class="urdu-rtl">{ai_reply}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(ai_reply)
            st.rerun()

        if st.session_state.escalate_recommended:
            st.warning(
                "🛠️ **Mechanic Inspection / Assistance Option:** Based on the symptoms, safety priority, or "
                "uncertainty so far, a physical inspection may be needed."
            )
            esc_c1, esc_c2 = st.columns(2)
            with esc_c1:
                if st.button("Open Find Mechanics (Demo Data)", type="primary", use_container_width=True):
                    st.session_state.nav_page = "Find Mechanics"
                    st.rerun()
            with esc_c2:
                if st.button("Request Roadside Assistance (Demo)", use_container_width=True):
                    st.session_state.nav_page = "Roadside Assistance"
                    st.rerun()


def render_find_mechanics_page() -> None:
    st.header("Find Mechanics (Prototype Demo Data)")
    st.warning(
        "**Important Prototype Disclosure:** Every workshop below is a fictional **DEMO** record. "
        "No live database, real mechanic verification, real phone numbers, or live GPS distance calculations "
        "are connected yet."
    )

    loc_c1, loc_c2 = st.columns([1.2, 1.8])
    with loc_c1:
        gps_consent = st.checkbox(
            "Grant browser/device location permission (Simulated in prototype — no live GPS read)"
        )
    with loc_c2:
        manual_location = st.text_input(
            "Manual City / Area (Used when GPS permission is denied or unavailable)",
            placeholder="e.g., Johar Town, Model Town, Tarnol, Karachi",
        )

    if gps_consent:
        st.caption(
            "📍 Location permission checked (prototype mode). Live GPS coordinates and distance calculations "
            "require production geolocation + mapping API integration."
        )
    else:
        st.caption(
            "🔒 Precise location is never exposed publicly and is only shared with explicit consent for a confirmed request."
        )

    f1, f2, f3, f4 = st.columns(4)
    with f1:
        city_filter = st.text_input("City", placeholder="e.g., Lahore")
    with f2:
        veh_filter = st.selectbox("Vehicle Category", ["All Vehicles"] + VEHICLE_TYPES)
    with f3:
        srv_filter = st.selectbox("Service Needed", SERVICE_CATEGORIES)
    with f4:
        avail_filter = st.selectbox("Availability", ["All", "Available", "Busy"])

    filtered_mechanics: List[Dict[str, Any]] = []
    for m in DEMO_MECHANICS:
        if city_filter.strip() and city_filter.strip().lower() not in m["city"].lower():
            continue
        if manual_location.strip() and (
            manual_location.strip().lower() not in m["city"].lower()
            and manual_location.strip().lower() not in m["area"].lower()
        ):
            continue
        if veh_filter != "All Vehicles" and veh_filter not in m["vehicle_types"]:
            continue
        if srv_filter != "All Services" and srv_filter not in m["services"]:
            continue
        if avail_filter != "All" and avail_filter.lower() not in m["availability"].lower():
            continue
        filtered_mechanics.append(m)

    st.markdown(f"#### Showing {len(filtered_mechanics)} Demo Workshop(s)")
    if not filtered_mechanics:
        st.info("No demo records match the selected filters. Try clearing City/Area or choosing 'All Vehicles'.")
    else:
        for m in filtered_mechanics:
            with st.container(border=True):
                top_l, top_r = st.columns([3, 1.2])
                with top_l:
                    st.markdown(f"### {m['name']}")
                    st.markdown(
                        f"**ID:** `{m['id']}` | **Verification:** {m['verified_badge']} | "
                        f"**Availability:** {m['availability']}"
                    )
                    st.markdown(
                        f"**Location:** {m['city']} — {m['area']} *(Distance: Not calculated in prototype)*"
                    )
                    st.markdown(f"**Vehicle Categories:** {', '.join(m['vehicle_types'])}")
                    st.markdown(f"**Services:** {', '.join(m['services'])}")
                    st.markdown(
                        f"**Experience:** {m['experience_years']} yrs | **Hours:** {m['hours']} | "
                        f"**Rating:** {m['rating_label']}"
                    )
                    st.caption(f"Contact: {m['phone']} — {m['notes']}")
                with top_r:
                    if st.button(f"Simulate Request ({m['id']})", key=f"btn_{m['id']}", use_container_width=True):
                        st.session_state.preselected_mech_id = m["id"]
                        st.session_state.nav_page = "Roadside Assistance"
                        st.rerun()


def render_roadside_assistance_page() -> None:
    st.header("Roadside Assistance & Service Request (Prototype Simulation)")
    st.info(
        "**Safety First:** If your vehicle has stopped near moving traffic, move yourself and passengers "
        "to a safe spot away from the road first and turn on hazard lights if safe. Never work under a vehicle "
        "supported only by a jack."
    )

    mech_options = [f"{m['id']} — {m['name']} ({m['city']}, {m['area']})" for m in DEMO_MECHANICS]
    default_idx = 0
    pre_id = st.session_state.get("preselected_mech_id", "")
    for i, opt in enumerate(mech_options):
        if pre_id and opt.startswith(pre_id):
            default_idx = i
            break

    selected_opt = st.selectbox("Select Demo Mechanic / Workshop", mech_options, index=default_idx)
    request_mode = st.selectbox(
        "Request Type (Prototype Simulation)",
        ["Roadside Breakdown Assistance (Demo)", "Workshop Inspection Booking (Demo)", "Message Inquiry (Demo)"],
    )
    veh_type = st.selectbox(
        "Vehicle Type",
        VEHICLE_TYPES,
        index=VEHICLE_TYPES.index(st.session_state.selected_vehicle_type),
    )
    manual_landmark = st.text_input(
        "Nearest Landmark / Area",
        placeholder="e.g., Near Doctors Hospital, Johar Town, Lahore",
    )
    issue_desc = st.text_area(
        "Problem Summary",
        placeholder="Describe symptoms, whether the vehicle can move safely, and any urgent risks...",
    )
    safe_confirmed = st.checkbox("I confirm I am in a safe location away from moving traffic (or seeking help safely).")
    location_consent = st.checkbox(
        "I explicitly consent to share my area/location details ONLY with the selected provider for this request."
    )

    if st.button("Submit Demo Request", type="primary"):
        if not location_consent:
            st.error(
                "Explicit location-sharing consent is required before submitting a request. "
                "Your location is never shared publicly."
            )
        elif not manual_landmark.strip() or not issue_desc.strip():
            st.error("Please enter both your nearest landmark/area and a brief problem summary.")
        else:
            booking_record = {
                "booking_id": f"DEMO-BK-{len(st.session_state.demo_bookings) + 1001}",
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "mechanic": selected_opt,
                "request_type": request_mode,
                "vehicle_type": veh_type,
                "landmark": manual_landmark.strip(),
                "issue": issue_desc.strip(),
                "safety_checked": safe_confirmed,
                "status": "Submitted (Demo Simulation)",
            }
            st.session_state.demo_bookings.insert(0, booking_record)
            st.success(
                f"Demo request **{booking_record['booking_id']}** recorded with status "
                f"**{booking_record['status']}**. (No real dispatch, SMS, or phone call occurs in prototype mode.)"
            )


def render_bookings_page() -> None:
    st.header("My Bookings & Diagnosis History (Session Memory)")
    st.caption(
        "Stored in current browser session memory only. Persistent multi-user history requires Supabase PostgreSQL + Auth."
    )

    tab_b1, tab_b2 = st.tabs(["Demo Service Requests", "AI Diagnosis History"])

    with tab_b1:
        if not st.session_state.demo_bookings:
            st.info("No demo service or roadside requests submitted in this session yet.")
        else:
            for idx, bk in enumerate(st.session_state.demo_bookings):
                with st.container(border=True):
                    st.markdown(f"**{bk['booking_id']}** — {bk['request_type']} | **Status:** `{bk['status']}`")
                    st.markdown(f"**Provider:** {bk['mechanic']}")
                    st.markdown(f"**Vehicle:** {bk['vehicle_type']} | **Area:** {bk['landmark']} | **Time:** {bk['created_at']}")
                    st.markdown(f"**Issue:** {bk['issue']}")
                    if bk["status"].startswith("Submitted"):
                        if st.button("Cancel Demo Request", key=f"cancel_{bk['booking_id']}_{idx}"):
                            st.session_state.demo_bookings[idx]["status"] = "Cancelled (Demo Simulation)"
                            st.rerun()

    with tab_b2:
        if not st.session_state.diagnosis_history:
            st.info("No archived AI diagnosis sessions yet. Click 'Save & New Chat' in AI Vehicle Diagnosis to store one.")
        else:
            for item in st.session_state.diagnosis_history:
                with st.container(border=True):
                    st.markdown(
                        f"**{item['timestamp']}** — {item['vehicle']} ({item['language']}) | "
                        f"Escalated: **{'Yes' if item['escalated'] else 'No'}**"
                    )
                    st.caption(item["summary"])


def render_profile_page() -> None:
    st.header("Profile & Saved Vehicles (Prototype Session)")
    st.info(
        "Authentication (Sign Up / Login / Logout), role-based access control (Customer, Mechanic, Admin), "
        "and persistent storage will be added when connecting Supabase."
    )

    with st.form("profile_form"):
        name_in = st.text_input("Display Name", value=st.session_state.user_profile["name"])
        city_in = st.text_input("Default City", value=st.session_state.user_profile["city"])
        saved_p = st.form_submit_button("Update Session Profile")
        if saved_p:
            st.session_state.user_profile["name"] = name_in.strip() or "Guest User"
            st.session_state.user_profile["city"] = city_in.strip() or "Lahore"
            st.success("Session profile updated.")

    st.divider()
    st.subheader("Saved Vehicles (Optional Quick-Fill)")
    for i, v in enumerate(st.session_state.saved_vehicles):
        c1, c2 = st.columns([4, 1])
        with c1:
            st.markdown(f"- **{v['label']}**: {v['type']} — {v['make_model']} ({v['fuel']})")
        with c2:
            if st.button("Remove", key=f"del_veh_{i}"):
                st.session_state.saved_vehicles.pop(i)
                st.rerun()

    with st.form("add_vehicle_form"):
        v_label = st.text_input("Nickname", placeholder="e.g., Family Car / Daily Bike")
        v_t = st.selectbox("Vehicle Type", VEHICLE_TYPES)
        v_mm = st.text_input("Make / Model / Year", placeholder="e.g., Toyota Corolla 2018")
        v_f = st.selectbox("Fuel Type", FUEL_TYPES)
        add_v = st.form_submit_button("Add Vehicle to Session")
        if add_v:
            if not v_mm.strip():
                st.error("Please enter Make / Model / Year.")
            else:
                st.session_state.saved_vehicles.append({
                    "label": v_label.strip() or "My Vehicle",
                    "type": v_t,
                    "make_model": v_mm.strip(),
                    "fuel": v_f,
                })
                st.success("Vehicle added to current session.")
                st.rerun()


# ==============================================================================
# 6. MAIN ENTRYPOINT
# ==============================================================================

def main() -> None:
    st.set_page_config(
        page_title="Asaan Mechanic's — AI Vehicle Diagnosis",
        page_icon="🚗",
        layout="wide",
    )
    init_session_state()
    inject_custom_css()

    nav_items = [
        "Home",
        "AI Vehicle Diagnosis",
        "Find Mechanics",
        "Roadside Assistance",
        "My Bookings",
        "Profile",
    ]
    selected_page = st.radio(
        "Main Navigation",
        options=nav_items,
        index=nav_items.index(st.session_state.nav_page),
        horizontal=True,
        label_visibility="collapsed",
    )
    st.session_state.nav_page = selected_page

    if selected_page == "Home":
        render_home_page()
    elif selected_page == "AI Vehicle Diagnosis":
        render_ai_diagnosis_page()
    elif selected_page == "Find Mechanics":
        render_find_mechanics_page()
    elif selected_page == "Roadside Assistance":
        render_roadside_assistance_page()
    elif selected_page == "My Bookings":
        render_bookings_page()
    elif selected_page == "Profile":
        render_profile_page()


if __name__ == "__main__":
    main()
