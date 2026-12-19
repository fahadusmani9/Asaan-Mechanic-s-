"""Native SVG roadside safety illustrations. Not a repair manual."""
from html import escape
import re

ICONS = {
    "park": '''<path d="M20 6 36 33H4L20 6Z" fill="#ffc875"/><path d="M20 15v8m0 4v.5" stroke="#422813" stroke-width="2.7" stroke-linecap="round"/>''',
    "battery": '''<rect x="5" y="10" width="30" height="22" rx="4" fill="#9ed3ff"/><path d="M10 7h5m10 0h5M11 21h8m-4-4v8m10-4h5" stroke="#18344e" stroke-width="2.6" stroke-linecap="round"/>''',
    "overheating": '''<path d="M17 8a4 4 0 0 1 8 0v16a8 8 0 1 1-8 0V8Z" fill="#ffd2ac"/><path d="M21 12v19m9-19h6m-6 7h5" stroke="#aa4a34" stroke-width="2.8" stroke-linecap="round"/>''',
    "tyre": '''<circle cx="20" cy="20" r="17" fill="#acd9f4"/><circle cx="20" cy="20" r="10" fill="#29445c"/><path d="M20 11v18m-9-9h18" stroke="#bdeafa" stroke-width="2"/>''',
    "brakes": '''<circle cx="20" cy="20" r="16" fill="#ffd0c0"/><circle cx="20" cy="20" r="11" fill="none" stroke="#ab4940" stroke-width="2.2"/><path d="M20 14v7m0 4v.7" stroke="#ab4940" stroke-width="2.7" stroke-linecap="round"/>''',
    "dashboard": '''<rect x="3" y="8" width="34" height="25" rx="6" fill="#b5dcfb"/><path d="M10 26a10 10 0 0 1 20 0m-10-1 6-7" fill="none" stroke="#264563" stroke-width="2.5" stroke-linecap="round"/>''',
    "mechanic": '''<circle cx="20" cy="20" r="17" fill="#b0eed4"/><path d="M12 29l5-6m0 0a6 6 0 0 1 7-9l-3 3 3 3 3-3a6 6 0 0 1-9 7l-5 6" fill="none" stroke="#205a47" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>''',
}
CAR = '''<path d="M50 111l21-35q7-10 19-10h74q15 0 24 9l27 28 14 4q17 4 17 20v20H34v-23q0-10 16-13Z" fill="#459cbb" stroke="#b5efff" stroke-width="2.4"/>
<path d="M82 76h78q11 0 19 9l18 20H65Z" fill="#172d48" stroke="#8bdcf3" stroke-width="2"/>
<path d="M125 76v29m-66 16h17m129-3h29" stroke="#b5efff" stroke-width="3" stroke-linecap="round"/>
<path d="M41 116h16v8H38Z" fill="#ffbc75"/>
<circle cx="77" cy="144" r="19" fill="#101e30" stroke="#91c8dd" stroke-width="2.7"/><circle cx="77" cy="144" r="7" fill="#719ab3"/>
<circle cx="198" cy="144" r="19" fill="#101e30" stroke="#91c8dd" stroke-width="2.7"/><circle cx="198" cy="144" r="7" fill="#719ab3"/>'''
BIKE = '''<circle cx="68" cy="143" r="22" fill="#111d2d" stroke="#9bd8f5" stroke-width="3"/><circle cx="196" cy="143" r="22" fill="#111d2d" stroke="#9bd8f5" stroke-width="3"/>
<path d="M68 143l34-35 35 35H68m34-35 64-6-29 41m29-41 30 41m-25-43-10-26 17-3m-76 37-11-17" fill="none" stroke="#a3deef" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M115 99q8-16 35-11l13 13-34 17-28-10m-11-17h27" fill="#448eae" stroke="#9bd8f5" stroke-width="2"/>
<path d="M161 75h20m-9 10h13m-64 56h23" stroke="#ffc983" stroke-width="2.8" stroke-linecap="round"/>'''
VAN = '''<path d="M32 82q0-10 10-10h114l18 13 33 15 27 4q12 4 12 16v27H32Z" fill="#488daa" stroke="#b5efff" stroke-width="2.5"/>
<path d="M46 83h100v24H46zm111 0 34 24h-34Z" fill="#172d48" stroke="#8bdcf3" stroke-width="2"/>
<circle cx="74" cy="145" r="18" fill="#101e30" stroke="#91c8dd" stroke-width="3"/><circle cx="74" cy="145" r="6" fill="#719ab3"/><circle cx="197" cy="145" r="18" fill="#101e30" stroke="#91c8dd" stroke-width="3"/><circle cx="197" cy="145" r="6" fill="#719ab3"/>'''

COPY = {
    "English": {
        "park": ("Park safely", "Move clear of traffic if you can. Switch on hazard lights if fitted."),
        "battery": ("Listen at start-up", "Note clicks, dim lights or slow cranking. These are clues, not a confirmed battery fault."),
        "overheating": ("Keep clear of heat", "Switch off after stopping. Do not open a hot radiator or coolant cap."),
        "tyre": ("Look at the tyre", "From a safe spot, look for a flat tyre or visible damage. Do not keep driving on a flat."),
        "brakes": ("Do not drive on", "If braking feels weak or a brake warning stays on, get professional help."),
        "dashboard": ("Note the warning", "Once parked, note the warning light, sound or change you noticed."),
        "urgent": ("Do not continue driving", "If there is smoke, a fuel leak, overheating or a brake problem, get professional help."),
        "mechanic": ("Ask a mechanic to inspect", "Share the symptom you noticed. Confirm the fault before replacing parts."),
        "tow": ("Arrange roadside help", "Ask a qualified mechanic or towing service to inspect the vehicle."),
    },
    "Roman Urdu": {
        "park": ("Safe jagah par rukain", "Agar mumkin ho to traffic se door ho jaayein. Hazard lights hon to on karein."),
        "battery": ("Start ki awaaz sunain", "Click, dim lights ya slow crank note karein. In se battery fault confirm nahi hota."),
        "overheating": ("Garam parts se door rahain", "Ruk kar engine band karein. Garam radiator ya coolant ka cap na kholein."),
        "tyre": ("Tyre ko dekhein", "Safe jagah se flat ya damage dekhein. Flat tyre par gaari na chalayein."),
        "brakes": ("Gaari aagay na chalayein", "Brake weak lage ya warning light on rahe to mechanic se madad lein."),
        "dashboard": ("Warning note karein", "Rukne ke baad warning light, awaaz ya symptom note karein."),
        "urgent": ("Drive na karein", "Dhuaan, fuel leak, overheating ya brake ka masla ho to professional madad lein."),
        "mechanic": ("Mechanic se check karwayein", "Symptom batayein. Parts change karne se pehle fault confirm karwayein."),
        "tow": ("Roadside help arrange karein", "Mechanic ya towing service se gaari check karwayein."),
    },
    "اردو (Urdu)": {
        "park": ("محفوظ جگہ رکیں", "اگر ممکن ہو تو ٹریفک سے دور ہو جائیں اور ہیزرڈ لائٹس آن کریں۔"),
        "battery": ("سٹارٹ کی آواز سنیں", "آواز، مدھم لائٹس یا انجن کا آہستہ گھومنا نوٹ کریں۔ یہ صرف علامات ہیں، ان سے بیٹری کی خرابی ثابت نہیں ہوتی۔"),
        "overheating": ("گرم حصوں سے دور رہیں", "رک کر انجن بند کریں۔ گرم ریڈی ایٹر یا کولنٹ کا ڈھکن نہ کھولیں۔"),
        "tyre": ("ٹائر کو دیکھیں", "محفوظ جگہ سے ٹائر میں ہوا یا نقصان دیکھیں۔ پنکچر پر گاڑی نہ چلائیں۔"),
        "brakes": ("گاڑی آگے نہ چلائیں", "بریک کمزور لگے یا وارننگ برقرار رہے تو مکینک سے مدد لیں۔"),
        "dashboard": ("وارننگ نوٹ کریں", "رکنے کے بعد وارننگ لائٹ، آواز یا مسئلہ نوٹ کریں۔"),
        "urgent": ("مزید ڈرائیونگ نہ کریں", "دھواں، ایندھن کا رساؤ، زیادہ حرارت یا بریک کا مسئلہ ہو تو مدد لیں۔"),
        "mechanic": ("مکینک سے معائنہ کروائیں", "علامات بتائیں۔ پرزے بدلنے سے پہلے خرابی کی تصدیق کروائیں۔"),
        "tow": ("روڈ سائیڈ مدد لیں", "کسی مستند مکینک یا ٹوئنگ سروس سے گاڑی کا معائنہ کروائیں۔"),
    },
}


def scene_svg(vehicle: str, role: str, category: str, urgent: bool = False) -> str:
    kind = str(vehicle).casefold()
    bike = "bike" in kind or "motorcycle" in kind
    art = BIKE if bike else VAN if "truck" in kind or "bus" in kind else CAR
    tone = "#ffb5a4" if urgent or category in {"overheating","brakes"} else "#8ce1c5"
    bg = "#193549" if role == "observe" else "#173545" if role == "park" else "#183e3d"
    road = '<path d="M16 167h247M27 179h33m25 0h32m25 0h32m25 0h32" stroke="#63869a" stroke-width="2.4" stroke-linecap="round"/>'
    art2 = art
    if role == "park":
        marker = '<path d="M123 26h94" stroke="#cee7fa" stroke-opacity=".24" stroke-width="2" stroke-dasharray="5 7"/><g transform="translate(15 36)">' + ICONS["park"] + '</g>'
    elif role == "observe":
        anchor_x,anchor_y = (196,143) if category in {"tyre","brakes"} else (133,103) if bike else (211,116)
        if category == "dashboard":
            # Illustrate the instrument panel rather than pointing to a random component.
            art2 = '<path d="M38 144a102 102 0 0 1 204 0Z" fill="#243e62" stroke="#a4cde8" stroke-width="3"/><circle cx="101" cy="114" r="31" fill="#172a49" stroke="#7ea6cc" stroke-width="3"/><circle cx="179" cy="114" r="31" fill="#172a49" stroke="#7ea6cc" stroke-width="3"/><path d="M102 114l11-17m67 17-12-16" stroke="#b8ddf0" stroke-width="3"/>'
            anchor_x,anchor_y= (140,130)
        # The halo means "notice this symptom", not the exact location of a part.
        marker = f'<circle cx="{anchor_x}" cy="{anchor_y}" r="25" fill="none" stroke="{tone}" stroke-width="3" stroke-dasharray="5 4"/><path d="M{anchor_x} {anchor_y-25} 142 65 83 65" fill="none" stroke="{tone}" stroke-width="2.7"/><g transform="translate(41 42)">{ICONS[category]}</g>'
    else:
        art2 = f'<g transform="translate(-1 38) scale(.78)">{art}</g>'
        marker = '<path d="M201 83h57v68h-57Z" fill="#275d59" stroke="#b5eddb" stroke-width="2"/><path d="m195 85 35-27 34 27m-48 65v-38h25v38" fill="none" stroke="#b5eddb" stroke-width="2.5" stroke-linejoin="round"/><g transform="translate(210 65) scale(.92)">'+ICONS["mechanic"]+'</g>'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="280" height="194" viewBox="0 0 280 194" role="img" aria-label="{escape(role)}">'
        f'<rect width="280" height="194" rx="18" fill="{bg}"/><circle cx="236" cy="39" r="52" fill="#6c9da9" opacity=".15"/>'
        f'{road}{art2}{marker}</svg>'
    )


def representative_vehicle(selected: str, symptom: str) -> str:
    """Use an explicitly named type in the symptom, otherwise the selected vehicle."""
    text = str(symptom).casefold()
    matches = [
        label for label, pattern in (
            ("Motorcycle / Bike", r"\b(?:bike|motorbike|motorcycle|scooter)\b|موٹر\s*سائیکل|بائیک"),
            ("Truck", r"\btruck\b|ٹرک"),
            ("Bus", r"\bbus\b|بس"),
            ("Car", r"\bcar\b"),
        ) if re.search(pattern, text)
    ]
    return matches[0] if len(matches) == 1 else selected


def illustrated_steps(vehicle: str, category: str, lang: str = "English", urgent: bool = False):
    """Return three pictures paired with short, localized next steps."""
    category = category if category in {"battery", "overheating", "tyre", "brakes", "dashboard"} else "dashboard"
    text = COPY.get(lang, COPY["English"])
    observe = "urgent" if urgent and category not in {"overheating", "brakes"} else category
    third = "tow" if urgent or category in {"overheating", "brakes"} else "mechanic"
    return [
        (scene_svg(vehicle, "park", category, urgent), *text["park"]),
        (scene_svg(vehicle, "observe", category, urgent), *text[observe]),
        (scene_svg(vehicle, "help", category, urgent), *text[third]),
    ]
