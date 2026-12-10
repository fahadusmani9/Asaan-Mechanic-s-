"""
Asaan Mechanic's — AI-First Vehicle Troubleshooting & Mechanic Escalation Prototype
Built for Pakistan (Cars, Motorcycles/Bikes, Trucks, Buses) in English, Urdu, and Roman Urdu.
"""

import os
from typing import Any, Dict, List, Optional, Tuple

import gradio as gr
from groq import Groq


# ==============================================================================
# 1. TEAM CREDITS & DEMO DATA (UPDATED CREDITS; CLEARLY LABELLED DEMO DATA)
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

# Clearly labelled fictional sample/demo records for prototyping ONLY.
# Never treat these as real workshops, verified providers, real phone numbers, or live distances.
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


# ==============================================================================
# 2. SYSTEM PROMPT & SAFETY / ESCALATION HELPERS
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


def get_groq_client() -> Tuple[Optional[Groq], Optional[str]]:
    """Safely initializes the Groq client from environment variable GROQ_API_KEY."""
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        return None, (
            "GROQ_API_KEY is not set in the environment. "
            "In Google Colab, add GROQ_API_KEY to Secrets (key icon on left) and load it into os.environ['GROQ_API_KEY']. "
            "You can still test the UI and demo mechanic search tab while configuring your API key."
        )
    try:
        return Groq(api_key=api_key), None
    except Exception as exc:
        return None, f"Could not initialize Groq client: {exc}"


def extract_messages_for_groq(
    chat_history: List[Dict[str, Any]],
    latest_user_msg: str,
    vehicle_type: str,
    make_model_year: str,
    fuel_type: str,
    language: str,
) -> List[Dict[str, str]]:
    """Converts Gradio chatbot messages + vehicle context into Groq chat completion messages."""
    context_header = (
        f"Selected Vehicle Type: {vehicle_type}\n"
        f"Make / Model / Year: {make_model_year.strip() or 'Not specified'}\n"
        f"Fuel Type: {fuel_type or 'Not specified'}\n"
        f"Preferred Language: {language}"
    )
    messages: List[Dict[str, str]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": f"Current Vehicle Context:\n{context_header}"},
    ]

    for item in chat_history or []:
        role = item.get("role")
        content = item.get("content")
        if role in ("user", "assistant") and isinstance(content, str) and content.strip():
            cleaned = content.replace("[ESCALATE_MECHANIC]", "").strip()
            messages.append({"role": role, "content": cleaned})

    messages.append({"role": "user", "content": latest_user_msg.strip()})
    return messages


def chat_with_ai(
    user_message: str,
    chat_history: Optional[List[Dict[str, Any]]],
    vehicle_type: str,
    make_model_year: str,
    fuel_type: str,
    language: str,
    manual_escalate: bool = False,
) -> Tuple[List[Dict[str, Any]], str, str, bool]:
    """
    Sends the conversation to Groq and updates chat history, escalation banner,
    and whether the 'Find a Nearby Mechanic' escalation prompt is shown.
    """
    history = list(chat_history or [])
    text = (user_message or "").strip()

    if not text:
        return (
            history,
            "",
            "⚠️ Please describe your vehicle problem first (in English, Urdu, or Roman Urdu).",
            bool(manual_escalate),
        )

    client, key_error = get_groq_client()
    if key_error:
        history.append({"role": "user", "content": text})
        history.append({
            "role": "assistant",
            "content": (
                f"**Preliminary AI Guidance Notice:** {key_error}\n\n"
                "**Immediate Safety Reminder:** If you have brake/steering issues, smoke/fire, a fuel leak, "
                "or are stopped in dangerous traffic, move to a safe spot away from traffic if safe, turn on hazard lights, "
                "and avoid driving until checked."
            ),
        })
        return (
            history,
            "",
            "💡 API key not configured yet. You can still open **Find Mechanics** to inspect clearly labelled demo workshops.",
            True,
        )

    messages = extract_messages_for_groq(
        chat_history=history,
        latest_user_msg=text,
        vehicle_type=vehicle_type,
        make_model_year=make_model_year,
        fuel_type=fuel_type,
        language=language,
    )

    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.35,
            max_tokens=700,
        )
        raw_reply = (completion.choices[0].message.content or "").strip()
    except Exception as exc:
        history.append({"role": "user", "content": text})
        history.append({
            "role": "assistant",
            "content": (
                f"**Connection / Service Error:** Could not reach the AI service ({exc}). "
                "Please check your network connection or Groq API quota and try again."
            ),
        })
        return (
            history,
            "",
            "⚠️ AI response failed. If you need immediate help, you can switch to **Find Mechanics** (demo data in prototype).",
            True,
        )

    should_escalate = ("[ESCALATE_MECHANIC]" in raw_reply) or bool(manual_escalate)
    clean_reply = raw_reply.replace("[ESCALATE_MECHANIC]", "").strip()

    disclaimer_footer = (
        "\n\n---\n*Preliminary AI guidance only — not a confirmed diagnosis, repair guarantee, or physical inspection.*"
    )
    if disclaimer_footer.strip() not in clean_reply:
        clean_reply = f"{clean_reply}{disclaimer_footer}"

    history.append({"role": "user", "content": text})
    history.append({"role": "assistant", "content": clean_reply})

    if should_escalate:
        status_msg = (
            "🛠️ **Mechanic Check Recommended:** Based on the symptoms or uncertainty so far, "
            "a physical inspection may be needed. Click **Find a Nearby Mechanic** below to view demo options."
        )
    else:
        status_msg = (
            "✅ **AI Troubleshooting Active:** Answer the follow-up question above to narrow down possibilities. "
            "You only need a mechanic if the issue stays unclear, needs physical inspection, or feels unsafe."
        )

    return history, "", status_msg, should_escalate


def reset_diagnosis() -> Tuple[List[Dict[str, Any]], str, str, bool]:
    """Clears the diagnosis chat and resets escalation state."""
    return (
        [],
        "",
        "Started a fresh diagnosis session. Describe your vehicle issue to begin.",
        False,
    )


def toggle_language_direction(language: str) -> str:
    """Returns updated status note for Urdu / Roman Urdu selection."""
    if "Urdu (اردو)" in language:
        return "اردو منتخب کی گئی ہے — آپ اردو میں گاڑی یا بائیک کا مسئلہ لکھ سکتے ہیں۔"
    if "Roman Urdu" in language:
        return "Roman Urdu selected — aap Roman Urdu mein apni gaari ya bike ka masla likh sakte hain."
    return "English selected — describe your vehicle symptoms clearly."


# ==============================================================================
# 3. NEARBY MECHANIC SEARCH (DEMO DATA + CONSENT-GATED LOCATION)
# ==============================================================================

def format_mechanics_markdown(
    city_query: str,
    area_query: str,
    vehicle_filter: str,
    service_filter: str,
    availability_filter: str,
    location_consent: bool,
    manual_location_note: str,
) -> Tuple[str, str]:
    """Filters clearly labelled DEMO_MECHANICS records without inventing real data."""
    city_q = (city_query or "").strip().lower()
    area_q = (area_query or "").strip().lower()
    manual_q = (manual_location_note or "").strip().lower()

    if location_consent:
        loc_banner = (
            "📍 **Browser/Device Location Consent Enabled (Prototype Mode):** "
            "Live GPS coordinates and real distance calculations are **not connected** in this prototype. "
            "Showing clearly labelled **DEMO** records filtered by your text criteria below."
        )
    else:
        manual_display = manual_location_note.strip() if manual_location_note.strip() else "None entered"
        loc_banner = (
            f"🔒 **Location Not Shared Precisely:** Precise location is never shared publicly and only used "
            f"with explicit consent for a confirmed request. Manual area note: *{manual_display}*."
        )

    matches: List[Dict[str, Any]] = []
    for m in DEMO_MECHANICS:
        if vehicle_filter != "All Vehicles" and vehicle_filter not in m["vehicle_types"]:
            continue
        if service_filter != "All Services" and service_filter not in m["services"]:
            continue
        if availability_filter != "All" and availability_filter.lower() not in m["availability"].lower():
            continue
        if city_q and city_q not in m["city"].lower():
            continue
        if area_q and (area_q not in m["area"].lower() and area_q not in m["city"].lower()):
            continue
        if manual_q and (
            manual_q not in m["city"].lower()
            and manual_q not in m["area"].lower()
            and manual_q not in m["name"].lower()
        ):
            continue
        matches.append(m)

    if not matches:
        empty_md = (
            "### No Matching Demo Workshops Found\n"
            "No fictional demo records matched those exact filters in this prototype. "
            "Try clearing the City/Area filter or selecting **All Vehicles** / **All Services**."
        )
        return loc_banner, empty_md

    cards: List[str] = [
        f"### Demo Mechanic Listings ({len(matches)} shown — Fictional Prototype Data Only)\n"
        "> **Disclaimer:** These entries are **DEMO** sample records for testing UI and escalation workflows. "
        "Names, hours, availability, ratings, and contact placeholders are **not** live or verified real-world providers."
    ]

    for m in matches:
        card = (
            f"#### {m['name']}  \n"
            f"- **ID & Status:** `{m['id']}` | **{m['verified_badge']}** | **Availability:** {m['availability']}\n"
            f"- **City / Area:** {m['city']} — {m['area']} *(Distance: Not calculated in prototype)*\n"
            f"- **Vehicle Specialization:** {', '.join(m['vehicle_types'])}\n"
            f"- **Services:** {', '.join(m['services'])}\n"
            f"- **Experience & Hours:** {m['experience_years']} yrs | {m['hours']}\n"
            f"- **Rating (Demo):** {m['rating']}\n"
            f"- **Contact:** {m['phone']}  \n"
            f"- *Note:* {m['notes']}"
        )
        cards.append(card)

    return loc_banner, "\n\n---\n\n".join(cards)


def submit_demo_request(
    selected_mechanic_label: str,
    action_type: str,
    share_location_with_mechanic: bool,
    issue_summary: str,
) -> str:
    """Simulates a non-production service/roadside request with explicit consent check."""
    if not selected_mechanic_label:
        return "⚠️ Please choose a demo mechanic option first."
    if not share_location_with_mechanic:
        return (
            "🔒 **Request Held (Consent Required):** Please check **'I explicitly consent to share my area/location "
            "for this demo service request'** before simulating a request. In production, precise location is shared "
            "only after explicit consent for a confirmed request."
        )
    summary_clean = (issue_summary or "").strip() or "No summary entered"
    return (
        f"🧪 **Simulated Demo Action Recorded ({action_type}):**\n"
        f"- **Selected Demo Entry:** {selected_mechanic_label}\n"
        f"- **Status (Demo):** Submitted (Prototype simulation only — no real call, SMS, chat, or dispatch occurs)\n"
        f"- **Consent:** Explicit consent checked for this simulated request\n"
        f"- **Issue Note:** {summary_clean}"
    )


# ==============================================================================
# 4. STYLING & GRADIO APP LAYOUT
# ==============================================================================

CUSTOM_CSS = """
.gradio-container {
    max-width: 1120px !important;
    margin: auto !important;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}
.hero-banner {
    background: linear-gradient(135deg, #0f4c81 0%, #1d6fa5 100%);
    color: #ffffff;
    padding: 24px 28px;
    border-radius: 14px;
    margin-bottom: 16px;
    box-shadow: 0 4px 14px rgba(15, 76, 129, 0.15);
}
.hero-banner h1 {
    margin: 0 0 6px 0;
    font-size: 2rem;
    color: #ffffff;
}
.hero-banner .tagline {
    font-size: 1.08rem;
    font-weight: 500;
    color: #e3f2fd;
    margin-bottom: 10px;
}
.hero-banner p {
    margin: 0;
    color: #f4f9ff;
    line-height: 1.55;
}
.team-card {
    background: #ffffff;
    border: 1px solid #d0e2f2;
    border-left: 5px solid #1565c0;
    border-radius: 12px;
    padding: 18px 20px;
    box-shadow: 0 2px 8px rgba(21, 101, 192, 0.06);
}
.team-card h3 {
    margin: 0 0 6px 0;
    color: #0d3b66;
    font-size: 1.2rem;
}
.team-role {
    color: #1565c0;
    font-weight: 600;
    font-size: 0.95rem;
    margin-bottom: 8px;
}
.team-contrib {
    color: #263238;
    margin: 0;
    line-height: 1.5;
}
.disclaimer-box {
    background: #f0f7ff;
    border: 1px solid #b6d4fe;
    color: #0c3c78;
    padding: 12px 16px;
    border-radius: 10px;
    font-size: 0.94rem;
}
.escalation-box {
    background: #fff8e6;
    border: 1px solid #f5c242;
    color: #5c4200;
    padding: 14px 16px;
    border-radius: 10px;
}
"""


def build_app() -> gr.Blocks:
    with gr.Blocks(title="Asaan Mechanic's — AI Vehicle Diagnosis") as demo:
        escalation_active = gr.State(False)

        with gr.Tabs() as main_tabs:
            # ==================================================================
            # TAB 1: HOME / LANDING PAGE (WITH UPDATED TEAM CREDITS)
            # ==================================================================
            with gr.TabItem("Home", id="tab_home"):
                gr.HTML(
                    """
                    <div class="hero-banner">
                        <h1>Asaan Mechanic's</h1>
                        <div class="tagline">Understand the Problem. Find Help When You Need It.</div>
                        <p>
                            A mobile-first vehicle troubleshooting assistant for Pakistan supporting
                            <strong>Cars</strong>, <strong>Motorcycles / Bikes</strong>, <strong>Trucks</strong>, and
                            <strong>Buses</strong> in English, Urdu, and Roman Urdu. Start with guided AI
                            troubleshooting first—and only look for a nearby mechanic when needed.
                        </p>
                    </div>
                    """
                )

                with gr.Row():
                    diagnose_cta_btn = gr.Button(
                        "🚗 Diagnose My Vehicle (Start AI Check)",
                        variant="primary",
                        size="lg",
                    )
                    browse_mech_cta_btn = gr.Button(
                        "🛠️ Find a Nearby Mechanic (Demo Listings)",
                        variant="secondary",
                        size="lg",
                    )

                gr.Markdown("### How Asaan Mechanic's Works (AI First, Mechanic Second)")
                gr.Markdown(
                    """
                    1. **Choose Vehicle & Language:** Select Car, Motorcycle / Bike, Truck, or Bus, and communicate in English, Roman Urdu, or Urdu.
                    2. **Describe Symptoms First:** Explain what is happening in plain words—the AI asks focused follow-up questions before jumping to conclusions.
                    3. **Get Preliminary Guidance & Safety Checks:** Understand likely possibilities, safe checks, and next steps without needing a mechanic for minor or clear questions.
                    4. **Escalate Only When Needed:** If an issue stays unclear, involves serious safety risks, or needs physical inspection, move to **Find a Nearby Mechanic** with your permission.
                    """
                )

                gr.HTML(
                    """
                    <div class="disclaimer-box">
                        <strong>Prototype & Safety Notice:</strong> Preliminary AI guidance is not a confirmed diagnosis,
                        repair guarantee, or physical inspection. Always prioritize personal safety away from moving traffic.
                        Mechanic records in this prototype are <strong>DEMO</strong> data only.
                    </div>
                    """
                )

                gr.Markdown("---")
                gr.Markdown("## Created by / Project Team")

                with gr.Row():
                    with gr.Column():
                        gr.HTML(
                            f"""
                            <div class="team-card">
                                <h3>{TEAM_CREDITS[0]["name"]}</h3>
                                <div class="team-role">Roles: {TEAM_CREDITS[0]["roles"]}</div>
                                <p class="team-contrib"><strong>Contribution:</strong> {TEAM_CREDITS[0]["contribution"]}</p>
                            </div>
                            """
                        )
                    with gr.Column():
                        gr.HTML(
                            f"""
                            <div class="team-card">
                                <h3>{TEAM_CREDITS[1]["name"]}</h3>
                                <div class="team-role">Roles: {TEAM_CREDITS[1]["roles"]}</div>
                                <p class="team-contrib"><strong>Contribution:</strong> {TEAM_CREDITS[1]["contribution"]}</p>
                            </div>
                            """
                        )

            # ==================================================================
            # TAB 2: AI VEHICLE DIAGNOSIS (PRIMARY CUSTOMER JOURNEY)
            # ==================================================================
            with gr.TabItem("AI Vehicle Diagnosis", id="tab_diagnosis"):
                gr.Markdown("## AI Vehicle Troubleshooting Assistant")
                gr.Markdown(
                    "Describe your vehicle problem first. The assistant will ask targeted follow-up questions "
                    "and share preliminary guidance. *Preliminary AI guidance only — not a substitute for a qualified mechanic.*"
                )

                with gr.Row():
                    with gr.Column(scale=1):
                        vehicle_type_dd = gr.Dropdown(
                            choices=VEHICLE_TYPES,
                            value="Car",
                            label="1. Vehicle Type",
                        )
                        language_dd = gr.Dropdown(
                            choices=LANGUAGES,
                            value="English",
                            label="2. Language",
                        )
                        make_model_tb = gr.Textbox(
                            label="3. Make / Model / Year (Optional)",
                            placeholder="e.g., Suzuki Alto 2021, Honda CG 125, Hino truck...",
                        )
                        fuel_type_dd = gr.Dropdown(
                            choices=["Not specified", "Petrol", "Diesel", "CNG / Hybrid / Electric"],
                            value="Not specified",
                            label="4. Fuel Type (Optional)",
                        )
                        lang_hint_md = gr.Markdown(
                            "English selected — describe your vehicle symptoms clearly."
                        )

                    with gr.Column(scale=2):
                        chatbot = gr.Chatbot(
                            label="Diagnostic Conversation",
                            height=380,
                        )
                        user_input_tb = gr.Textbox(
                            label="Describe the issue or answer the follow-up question",
                            placeholder="Example: My car starts but overheats in traffic after 15 minutes, or bike won't self-start...",
                            lines=2,
                        )
                        with gr.Row():
                            send_btn = gr.Button("Send to AI Assistant", variant="primary")
                            clear_btn = gr.Button("New Diagnosis", variant="secondary")
                            escalate_now_btn = gr.Button(
                                "Find a Nearby Mechanic",
                                variant="secondary",
                            )

                status_banner = gr.Markdown(
                    "Ready. Select your vehicle type and describe what is happening."
                )

                with gr.Group(visible=False) as escalation_panel:
                    gr.HTML(
                        """
                        <div class="escalation-box">
                            <strong>Physical Inspection / Mechanic Option Available:</strong>
                            The AI indicated uncertainty, a potentially serious issue, or a need for hands-on inspection
                            (or you selected nearby mechanic help). You can now review clearly labelled <strong>DEMO</strong>
                            mechanic listings in the <em>Find Mechanics</em> tab.
                        </div>
                        """
                    )
                    go_to_mechanics_btn = gr.Button(
                        "Go to Find Mechanics (Demo Data)",
                        variant="primary",
                    )

            # ==================================================================
            # TAB 3: FIND MECHANICS (DEMO DATA + CONSENT-GATED LOCATION)
            # ==================================================================
            with gr.TabItem("Find Mechanics", id="tab_mechanics"):
                gr.Markdown("## Find a Nearby Mechanic (Prototype Demo Data)")
                gr.Markdown(
                    "> **Important:** All mechanic profiles below are **DEMO** sample records for prototyping. "
                    "No real workshops, verified statuses, live distances, or real phone numbers are connected yet."
                )

                with gr.Row():
                    loc_consent_cb = gr.Checkbox(
                        label="I grant permission to use device/area location search (Prototype simulation only)",
                        value=False,
                    )
                    manual_loc_tb = gr.Textbox(
                        label="Manual City / Area (Used if GPS is off, denied, or unavailable)",
                        placeholder="e.g., Johar Town Lahore, Model Town, Tarnol, Karachi...",
                    )

                with gr.Row():
                    city_filter_tb = gr.Textbox(
                        label="Filter by City",
                        placeholder="e.g., Lahore",
                    )
                    area_filter_tb = gr.Textbox(
                        label="Filter by Area",
                        placeholder="e.g., Johar Town",
                    )
                    veh_filter_dd = gr.Dropdown(
                        choices=["All Vehicles"] + VEHICLE_TYPES,
                        value="All Vehicles",
                        label="Vehicle Category",
                    )
                    srv_filter_dd = gr.Dropdown(
                        choices=[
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
                            "Roadside Breakdown",
                        ],
                        value="All Services",
                        label="Service Needed",
                    )
                    avail_filter_dd = gr.Dropdown(
                        choices=["All", "Available", "Busy"],
                        value="All",
                        label="Availability",
                    )

                search_mech_btn = gr.Button("Search Demo Mechanics", variant="primary")

                loc_status_md = gr.Markdown("")
                mechanics_list_md = gr.Markdown("")

                gr.Markdown("---")
                gr.Markdown("### Simulate Service / Roadside Request (Demo Only — Explicit Consent Required)")
                with gr.Row():
                    mech_choice_dd = gr.Dropdown(
                        choices=[f"{m['id']} — {m['name']} ({m['city']})" for m in DEMO_MECHANICS],
                        value=f"{DEMO_MECHANICS[0]['id']} — {DEMO_MECHANICS[0]['name']} ({DEMO_MECHANICS[0]['city']})",
                        label="Select Demo Listing",
                    )
                    action_type_dd = gr.Dropdown(
                        choices=["Request Roadside Assistance (Demo)", "Message / Inquiry (Demo)", "Call Placeholder (Demo)"],
                        value="Request Roadside Assistance (Demo)",
                        label="Action Type",
                    )
                share_consent_cb = gr.Checkbox(
                    label="I explicitly consent to share my area/location for this demo service request",
                    value=False,
                )
                issue_summary_tb = gr.Textbox(
                    label="Brief Issue Summary for Request",
                    placeholder="e.g., Car overheating near Johar Town; need safe check.",
                )
                submit_req_btn = gr.Button("Submit Demo Request", variant="secondary")
                req_result_md = gr.Markdown("")

        # ======================================================================
        # EVENT WIRING
        # ======================================================================
        def _show_escalation(current_state: bool) -> Tuple[bool, Any]:
            return True, gr.update(visible=True)

        def _sync_escalation_ui(flag: bool) -> Any:
            return gr.update(visible=bool(flag))

        diagnose_cta_btn.click(
            fn=lambda: gr.Tabs(selected="tab_diagnosis"),
            inputs=None,
            outputs=main_tabs,
        )
        browse_mech_cta_btn.click(
            fn=lambda: gr.Tabs(selected="tab_mechanics"),
            inputs=None,
            outputs=main_tabs,
        )

        language_dd.change(
            fn=toggle_language_direction,
            inputs=[language_dd],
            outputs=[lang_hint_md],
        )

        send_inputs = [
            user_input_tb,
            chatbot,
            vehicle_type_dd,
            make_model_tb,
            fuel_type_dd,
            language_dd,
            escalation_active,
        ]
        send_outputs = [
            chatbot,
            user_input_tb,
            status_banner,
            escalation_active,
        ]

        send_btn.click(
            fn=chat_with_ai,
            inputs=send_inputs,
            outputs=send_outputs,
        ).then(
            fn=_sync_escalation_ui,
            inputs=[escalation_active],
            outputs=[escalation_panel],
        )

        user_input_tb.submit(
            fn=chat_with_ai,
            inputs=send_inputs,
            outputs=send_outputs,
        ).then(
            fn=_sync_escalation_ui,
            inputs=[escalation_active],
            outputs=[escalation_panel],
        )

        clear_btn.click(
            fn=reset_diagnosis,
            inputs=None,
            outputs=[chatbot, user_input_tb, status_banner, escalation_active],
        ).then(
            fn=_sync_escalation_ui,
            inputs=[escalation_active],
            outputs=[escalation_panel],
        )

        escalate_now_btn.click(
            fn=_show_escalation,
            inputs=[escalation_active],
            outputs=[escalation_active, escalation_panel],
        )

        go_to_mechanics_btn.click(
            fn=lambda: gr.Tabs(selected="tab_mechanics"),
            inputs=None,
            outputs=main_tabs,
        )

        mech_filter_inputs = [
            city_filter_tb,
            area_filter_tb,
            veh_filter_dd,
            srv_filter_dd,
            avail_filter_dd,
            loc_consent_cb,
            manual_loc_tb,
        ]
        search_mech_btn.click(
            fn=format_mechanics_markdown,
            inputs=mech_filter_inputs,
            outputs=[loc_status_md, mechanics_list_md],
        )

        demo.load(
            fn=format_mechanics_markdown,