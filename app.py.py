import os
from typing import Any, Dict, List, Optional, Tuple

import streamlit as st
from groq import Groq

# ==============================================================================
# 1. TEAM CREDITS & DEMO DATA (CLEARLY LABELLED DEMO DATA ONLY)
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

# Fictional sample/demo records for prototyping ONLY. Never treat as real/verified workshops.
DEMO_MECHANICS: List[Dict[str, Any]] = [
    {
        "id": "DEMO-101",
        "name": "[DEMO] Tariq Auto & EFI Works",
        "city": "Lahore",
        "area": "Johar Town",
        "vehicle_types": ["Car"],
        "services": ["Engine Diagnostics", "Overheating & Cooling", "Battery & Electrical", "Brakes"],
        "experience_years": 11,
        "hours": "09:00 AM – 09:00 PM (Demo)",
        "availability": "Available (Demo)",
        "verified_badge": "Unverified Demo Record",
        "phone": "DEMO — Not a real number",
        "rating": "4.6 ★ (Demo Sample — 18 reviews)",
        "notes": "Sample demo workshop profile for UI & escalation testing.",
    },
    {
        "id": "DEMO-102",
        "name": "[DEMO] Bilal Bike & Tune-Up Point",
        "city": "Lahore",
        "area": "Model Town",
        "vehicle_types": ["Motorcycle / Bike"],
        "services": ["Starting & Ignition", "Tyre Puncture & Wheel", "Carburetor / Fuel", "Chain & Brakes"],
        "experience_years": 7,
        "hours": "08:30 AM – 10:00 PM (Demo)",
        "availability": "Available (Demo)",
        "verified_badge": "Unverified Demo Record",
        "phone": "DEMO — Not a real number",
        "rating": "4.5 ★ (Demo Sample — 12 reviews)",
        "notes": "Sample demo bike mechanic profile for prototyping.",
    },
    {
        "id": "DEMO-103",
        "name": "[DEMO] National Highway Heavy Diesel & Brake Care",
        "city": "Islamabad / Rawalpindi",
        "area": "GT Road / Tarnol",
        "vehicle_types": ["Truck", "Bus"],
        "services": ["Air Brakes", "Engine & Smoke Check", "Overheating & Cooling", "Roadside Breakdown"],
        "experience_years": 14,
        "hours": "24 Hours (Demo)",
        "availability": "Available (Demo)",
        "verified_badge": "Unverified Demo Record",
        "phone": "DEMO — Not a real number",
        "rating": "4.7 ★ (Demo Sample — 24 reviews)",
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
        "rating": "4.4 ★ (Demo Sample — 15 reviews)",
        "notes": "Sample demo listing in Karachi for manual area filtering tests.",
    },
]

SYSTEM_PROMPT = """You are Asaan Mechanic's AI Vehicle Assistant for Pakistan.
You help owners of Cars, Motorcycles/Bikes, Trucks, and Buses troubleshoot vehicle issues in English, Urdu, or Roman Urdu.

CORE RULES:
1. AI FIRST, MECHANIC SECOND:
   - Do NOT immediately push a mechanic for routine or clear issues when helpful safe guidance can be given first.
   - Ask focused diagnostic follow-up questions (1 to 2 at a time) rather than guessing blindly from a vague statement.
   - Use any provided vehicle details (vehicle type, make/model/year, fuel type) and ask symptom-specific questions.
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
    key = os.environ.get("GROQ_API_KEY", "").strip()
    if key:
        return key
    try:
        secret_key = st.secrets.get("GROQ_API_KEY", "")
        if isinstance(secret_key, str) and secret_key.strip():
            return secret_key.strip()
    except Exception:
        pass
    return None


def ask_groq(
    messages_history: List[Dict[str, str]],
    user_text: str,
    vehicle_type: str,
    make_model_year: str,
    fuel_type: str,
    language: str,
) -> Tuple[str, bool]:
    api_key = get_api_key()
    if not api_key:
        return (
            "**Preliminary AI Guidance Notice:** `GROQ_API_KEY` is not set. Add `GROQ_API_KEY` in "
            "Streamlit Secrets or environment variables to enable live AI responses.\n\n"
            "**Safety Reminder:** If you have brake/steering problems, smoke/fire, a fuel leak, or are in "
            "dangerous traffic, move to a safe spot away from traffic if safe, turn on hazard lights, and avoid driving.",
            True,
        )

    context_msg = (
        f"Vehicle Type: {vehicle_type}\n"
        f"Make / Model / Year: {make_model_year.strip() or 'Not specified'}\n"
        f"Fuel Type: {fuel_type}\n"
        f"Language: {language}"
    )

    payload: List[Dict[str, str]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": f"Current Vehicle Context:\n{context_msg}"},
    ]
    for item in messages_history:
        if item.get("role") in ("user", "assistant") and item.get("content"):
            payload.append({
                "role": item["role"],
                "content": item["content"].replace("[ESCALATE_MECHANIC]", "").strip(),
            })
    payload.append({"role": "user", "content": user_text.strip()})

    try:
        client = Groq(api_key=api_key)
        resp = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=payload,
            temperature=0.35,
            max_tokens=700,
        )
        raw = (resp.choices[0].message.content or "").strip()
    except Exception as exc:
        return (
            f"**Connection / Service Error:** Could not get a response from Groq ({exc}).",
            True,
        )

    escalate = "[ESCALATE_MECHANIC]" in raw
    clean = raw.replace("[ESCALATE_MECHANIC]", "").strip()
    footer = (
        "\n\n---\n*Preliminary AI guidance only — not a confirmed diagnosis, "
        "repair guarantee, or physical inspection.*"
    )
    if footer.strip() not in clean:
        clean = f"{clean}{footer}"
    return clean, escalate


def main() -> None:
    st.set_page_config(
        page_title="Asaan Mechanic's — AI Vehicle Diagnosis",
        page_icon="🚗",
        layout="wide",
    )

    st.markdown(
        """
        <style>
        .hero-box {
            background: linear-gradient(135deg, #0f4c81 0%, #1d6fa5 100%);
            color: #ffffff;
            padding: 22px 26px;
            border-radius: 12px;
            margin-bottom: 14px;
        }
        .team-card {
            background: #ffffff;
            border: 1px solid #d0e2f2;
            border-left: 5px solid #1565c0;
            border-radius: 10px;
            padding: 16px 18px;
            margin-bottom: 10px;
        }
        .team-name { font-size: 1.15rem; font-weight: 700; color: #0d3b66; margin-bottom: 4px; }
        .team-role { font-size: 0.92rem; font-weight: 600; color: #1565c0; margin-bottom: 6px; }
        .team-desc { font-size: 0.95rem; color: #263238; margin: 0; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "escalate_flag" not in st.session_state:
        st.session_state.escalate_flag = False
    if "active_nav" not in st.session_state:
        st.session_state.active_nav = "Home"

    nav_options = ["Home", "AI Vehicle Diagnosis", "Find Mechanics"]
    selected_nav = st.radio(
        "Navigation",
        options=nav_options,
        index=nav_options.index(st.session_state.active_nav),
        horizontal=True,
    )
    st.session_state.active_nav = selected_nav

    if selected_nav == "Home":
        st.markdown(
            """
            <div class="hero-box">
                <h1 style="margin:0;color:#fff;">Asaan Mechanic's</h1>
                <div style="font-size:1.05rem;color:#e3f2fd;margin:6px 0 8px 0;">
                    Understand the Problem. Find Help When You Need It.
                </div>
                <p style="margin:0;color:#f4f9ff;">
                    AI-first vehicle troubleshooting for Pakistan supporting Cars, Motorcycles / Bikes,
                    Trucks, and Buses in English, Roman Urdu, and Urdu.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("🚗 Diagnose My Vehicle", type="primary", use_container_width=True):
                st.session_state.active_nav = "AI Vehicle Diagnosis"
                st.rerun()
        with col_b:
            if st.button("🛠️ Find a Nearby Mechanic (Demo)", use_container_width=True):
                st.session_state.active_nav = "Find Mechanics"
                st.rerun()

        st.info(
            "Preliminary AI guidance only — not a confirmed diagnosis, repair guarantee, or "
            "physical inspection. Mechanic listings in this prototype are DEMO data only."
        )

        st.markdown("### Created by / Project Team")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(
                f"""
                <div class="team-card">
                    <div class="team-name">{TEAM_CREDITS[0]["name"]}</div>
                    <div class="team-role">Roles: {TEAM_CREDITS[0]["roles"]}</div>
                    <p class="team-desc"><strong>Contribution:</strong> {TEAM_CREDITS[0]["contribution"]}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown(
                f"""
                <div class="team-card">
                    <div class="team-name">{TEAM_CREDITS[1]["name"]}</div>
                    <div class="team-role">Roles: {TEAM_CREDITS[1]["roles"]}</div>
                    <p class="team-desc"><strong>Contribution:</strong> {TEAM_CREDITS[1]["contribution"]}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    elif selected_nav == "AI Vehicle Diagnosis":
        st.header("AI Vehicle Troubleshooting Assistant")
        st.caption(
            "Preliminary AI guidance only — not a substitute for a qualified mechanic. "
            "AI troubleshooting comes first; nearby mechanic search is offered when needed."
        )

        left_col, right_col = st.columns([1, 2])
        with left_col:
            v_type = st.selectbox("Vehicle Type", VEHICLE_TYPES, index=0)
            lang = st.selectbox("Language", LANGUAGES, index=0)
            make_model = st.text_input("Make / Model / Year (Optional)", placeholder="Suzuki Alto 2021")
            fuel = st.selectbox(
                "Fuel Type (Optional)",
                ["Not specified", "Petrol", "Diesel", "CNG / Hybrid / Electric"],
                index=0,
            )
            if st.button("Reset Conversation"):
                st.session_state.messages = []
                st.session_state.escalate_flag = False
                st.rerun()
            if st.button("Find a Nearby Mechanic"):
                st.session_state.escalate_flag = True
                st.session_state.active_nav = "Find Mechanics"
                st.rerun()

        with right_col:
            for msg in st.session_state.messages:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])

            prompt = st.chat_input("Describe the vehicle problem in English, Roman Urdu, or Urdu...")
            if prompt:
                st.session_state.messages.append({"role": "user", "content": prompt})
                with st.chat_message("user"):
                    st.markdown(prompt)

                reply, should_esc = ask_groq(
                    st.session_state.messages[:-1],
                    prompt,
                    v_type,
                    make_model,
                    fuel,
                    lang,
                )
                st.session_state.messages.append({"role": "assistant", "content": reply})
                if should_esc:
                    st.session_state.escalate_flag = True

                with st.chat_message("assistant"):
                    st.markdown(reply)

        if st.session_state.escalate_flag:
            st.warning(
                "Physical inspection or nearby mechanic help may be needed based on the conversation "
                "or safety context. Open **Find Mechanics** to review clearly labelled **DEMO** records."
            )

    else:
        st.header("Find a Nearby Mechanic (Prototype Demo Data)")
        st.warning(
            "All listings below are fictional **DEMO** records for prototyping only. "
            "No real workshops, verified statuses, live GPS distances, or real phone numbers are connected."
        )

        consent_loc = st.checkbox(
            "I grant permission to use location search in this prototype (no live GPS distance calculated)"
        )
        manual_area = st.text_input(
            "Manual City / Area (if GPS is off, denied, or unavailable)",
            placeholder="e.g., Johar Town, Model Town, Tarnol, Karachi",
        )

        f1, f2, f3 = st.columns(3)
        with f1:
            city_f = st.text_input("City Filter", placeholder="e.g., Lahore")
        with f2:
            veh_f = st.selectbox("Vehicle Category", ["All Vehicles"] + VEHICLE_TYPES, index=0)
        with f3:
            avail_f = st.selectbox("Availability", ["All", "Available", "Busy"], index=0)

        filtered = []
        for m in DEMO_MECHANICS:
            if city_f.strip() and city_f.strip().lower() not in m["city"].lower():
                continue
            if manual_area.strip() and (
                manual_area.strip().lower() not in m["city"].lower()
                and manual_area.strip().lower() not in m["area"].lower()
            ):
                continue
            if veh_f != "All Vehicles" and veh_f not in m["vehicle_types"]:
                continue
            if avail_f != "All" and avail_f.lower() not in m["availability"].lower():
                continue
            filtered.append(m)

        st.caption(f"Location consent checked: {consent_loc}")

        if not filtered:
            st.info("No demo records match those filters. Clear a filter to see all demo entries.")
        else:
            for m in filtered:
                with st.expander(f"{m['name']} — {m['city']} ({m['area']})", expanded=True):
                    st.write(f"**ID:** `{m['id']}` | **Status:** {m['verified_badge']} | **Availability:** {m['availability']}")
                    st.write(f"**Vehicles:** {', '.join(m['vehicle_types'])} | **Experience:** {m['experience_years']} yrs")
                    st.write(f"**Services:** {', '.join(m['services'])}")
                    st.write(f"**Hours:** {m['hours']} | **Rating:** {m['rating']}")
                    st.write(f"**Contact:** {m['phone']} | *Distance: Not calculated in prototype*")

        st.divider()
        st.subheader("Simulate Demo Service / Roadside Request")
        chosen = st.selectbox(
            "Choose Demo Listing",
            [f"{m['id']} — {m['name']}" for m in DEMO_MECHANICS],
        )
        req_type = st.selectbox(
            "Action Type (Demo)",
            ["Request Roadside Assistance (Demo)", "Message / Inquiry (Demo)", "Call Placeholder (Demo)"],
        )
        share_ok = st.checkbox(
            "I explicitly consent to share my area/location note for this simulated demo request"
        )
        note_txt = st.text_input("Brief Issue Summary")
        if st.button("Submit Demo Request"):
            if not share_ok:
                st.error("Please check the explicit consent box first.")
            else:
                st.success(
                    f"Simulated **{req_type}** recorded for **{chosen}** "
                    f"(Status: Submitted [Demo]; Note: {note_txt.strip() or 'None'})."
                )


if __name__ == "__main__":
    main()
