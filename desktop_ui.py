"""Presentation components for Asaan Mechanic's desktop workspace."""

from html import escape

import streamlit as st

ROUTE_ART = """<svg viewBox="0 0 560 280" aria-hidden="true" focusable="false">
<defs>
<pattern id="atlas-grid" width="32" height="32" patternUnits="userSpaceOnUse">
<path d="M32 0H0V32" fill="none" stroke="#aecbd0" stroke-opacity=".17"/>
</pattern>
<linearGradient id="route-glow"><stop stop-color="#4fd1bb"/><stop offset="1" stop-color="#ffcc81"/></linearGradient>
</defs>
<rect width="560" height="280" fill="url(#atlas-grid)"/>
<g fill="none" stroke="#78adb1" stroke-opacity=".35" stroke-width="1.4">
<path d="M0 173 102 116 167 117 232 43 420 40 560 100M115 0l55 57 133 15 78 61 179 4M0 227l155 14 77-56 124 2 204-70M65 280l57-94 195-32 70-89 11-65M270 280l44-54 160-14 86 38M186 280l11-52 155-40 93-82 95-7"/>
<path d="m16 19 82 29 63 3m241 186 52 43m-101-280-8 80m155-16 60 3m-60 142 60-31"/>
</g>
<path d="M102 210C142 210 166 173 204 174L280 173C322 171 327 122 356 115L422 115C445 114 456 101 456 77" fill="none" stroke="#51cfb6" stroke-opacity=".16" stroke-width="18" stroke-linecap="round"/>
<path d="M102 210C142 210 166 173 204 174L280 173C322 171 327 122 356 115L422 115C445 114 456 101 456 77" fill="none" stroke="url(#route-glow)" stroke-width="4" stroke-linecap="round"/>
<circle cx="102" cy="210" r="10" fill="#103339" stroke="#72ebd0" stroke-width="3"/>
<circle cx="102" cy="210" r="3" fill="#72ebd0"/>
<path d="M456 42c-11 0-19 8-19 18 0 13 19 30 19 30s19-17 19-30c0-10-8-18-19-18Z" fill="#ffd495"/>
<circle cx="456" cy="60" r="6" fill="#103339"/>
<g fill="#d8f1ef" font-size="9" font-family="system-ui,sans-serif" font-weight="650" letter-spacing="2.1">
<text x="76" y="240">01 / START</text><text x="398" y="32">02 / NEXT STEP</text>
</g></svg>"""

DESKTOP_CSS = """
<style>
:root {
  --am-ink: #102c33; --am-muted: #50686d; --am-border: #dce7e8;
  --am-canvas: #f3f7f7; --am-teal: #146453; --am-dark: #112e34;
}
[data-testid="stAppViewContainer"] {background:#f3f7f7; color:var(--am-ink);}
[data-testid="stHeader"] {background:rgba(243,247,247,.97); border-color:#e1eceb;}
[data-testid="stMainBlockContainer"] {max-width:1320px; padding:2.15rem 2.15rem 3rem;}
[data-testid="stSidebar"] {background:#112f35;}
[data-testid="stSidebar"] [data-testid="stSidebarContent"] {padding-top:.9rem;}
[data-testid="stVerticalBlockBorderWrapper"] {border:1px solid var(--am-border)!important;background:#fff!important;}
.stButton > button, [data-testid="stLinkButton"] a {border-radius:9px!important;}
.stButton > button[kind="primary"] {background:#146453!important;border-color:#146453!important;}
.stButton > button[kind="primary"]:hover {background:#0e5145!important;border-color:#0e5145!important;}
.stButton > button[kind="secondary"] {border-color:#cadbdc!important;color:#183a3e!important;}
.stButton > button:focus-visible, [data-testid="stLinkButton"] a:focus-visible,
[data-testid="stExpander"] summary:focus-visible {outline:2px solid #0b665f;outline-offset:3px;}
.am-hero {position:relative; overflow:hidden; isolation:isolate; color:#fff; background:linear-gradient(115deg,#0c262d,#15434a); border-radius:21px; min-height:264px; display:flex; align-items:center; margin:.25rem 0 .65rem;}
.am-hero-copy {position:relative;z-index:1;width:58%;padding:2.15rem 2.5rem;}
.am-hero-kicker {display:inline-block;color:#8de8cf;font-size:.72rem;font-weight:800;letter-spacing:.15em;text-transform:uppercase;margin:0 0 .75rem;}
.am-hero h1 {font-size:clamp(2.1rem,4vw,3.4rem)!important;line-height:1.08!important;letter-spacing:-.045em;margin:0 0 .75rem!important;padding:0!important;color:#fff!important;}
.am-hero p {color:#deeeef;max-width:36ch;line-height:1.58;margin:0;font-size:1.04rem;}
.am-art {position:absolute;inset:0 0 0 auto;width:56%;display:grid;place-items:center;}
.am-art::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,#102f35 0%,transparent 30%);pointer-events:none;}
.am-art svg {width:100%; height:100%; display:block;}
.am-hero[dir="rtl"] .am-art {inset:0 auto 0 0;transform:scaleX(-1);}
.am-hero[dir="rtl"] .am-art svg text {display:none;}
.am-page-head {padding:1.05rem 1.35rem 1.12rem;background:#e8f0ef;border-radius:13px;border-left:4px solid #146453;margin:.1rem 0 .35rem;}
.am-page-head .am-hero-kicker {color:#146453;margin-bottom:.3rem;}
.am-page-head h2 {margin:0!important;padding:0!important;letter-spacing:-.025em;color:#102c33;}
.am-page-head p {margin:.34rem 0 0;color:#446167;}
.am-card-tag {display:inline-block; text-transform:uppercase; color:#146453; font-size:.68rem; letter-spacing:.13em;font-weight:800; padding:.25rem .5rem; border-radius:5px;background:#e7f4ef;margin:.2rem 0 .15rem;}
[class*="st-key-desktop_action_"] h3 {margin:0!important;padding:.2rem 0!important;font-size:1.28rem!important;line-height:1.22!important;}
[class*="st-key-desktop_action_"] [data-testid="stCaptionContainer"] {min-height:2.75rem;}
@media(min-width:1000px){[class*="st-key-desktop_action_"]{background:#fff;}}
.am-credit {color:#50686d; padding:.75rem 0; border-top:1px solid #dce7e8;}
@media(max-width:960px){ .am-hero-copy {width:62%;padding:1.65rem;} }
@media(max-width:680px){
  [data-testid="stMainBlockContainer"]{padding:1rem 1rem 2rem;}
  .am-hero{min-height:0;} .am-hero-copy{width:100%;padding:1.4rem;}
  .am-art{opacity:.15;width:75%;} .am-hero h1{font-size:2.1rem!important;}
}
</style>
"""

def inject_desktop_styles() -> None:
    st.markdown(DESKTOP_CSS, unsafe_allow_html=True)


def hero(title: str, kicker: str, body: str, *, rtl: bool = False) -> None:
    st.markdown(
        f'<section class="am-hero" dir="{"rtl" if rtl else "ltr"}">'
        f'<div class="am-hero-copy"><span class="am-hero-kicker">{escape(kicker)}</span>'
        f'<h1>{escape(title)}</h1><p>{escape(body)}</p></div>'
        f'<div class="am-art">{ROUTE_ART}</div></section>',
        unsafe_allow_html=True,
    )


def section_header(title: str, kicker: str, body: str, *, rtl: bool = False) -> None:
    st.markdown(
        f'<section class="am-page-head" dir="{"rtl" if rtl else "ltr"}">'
        f'<span class="am-hero-kicker">{escape(kicker)}</span><h2>{escape(title)}</h2>'
        f'<p>{escape(body)}</p></section>',
        unsafe_allow_html=True,
    )


def tag(text: str) -> None:
    st.markdown(f'<span class="am-card-tag">{escape(text)}</span>', unsafe_allow_html=True)
