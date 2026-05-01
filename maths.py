import streamlit as st
import google.generativeai as genai
import re
import time

# ═══════════════════════════════════════════════════════════════
#  APP IDENTITY
# ═══════════════════════════════════════════════════════════════
APP_NAME    = "MathSage"
APP_ICON    = "∑"
APP_TAGLINE = "Class 10 · Maths · AI Tutor"
PAGE_TITLE  = "MathSage – Class 10 AI Tutor"

# ═══════════════════════════════════════════════════════════════
#  GEMINI MODEL CONFIG
#  Models: gemini-1.5-flash (fast), gemini-1.5-pro (smarter)
# ═══════════════════════════════════════════════════════════════
MODEL_NAME  = "gemini-2.5-flash"
TEMPERATURE = 0.7
MAX_TOKENS  = 2048

GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]

# ═══════════════════════════════════════════════════════════════
#  PAGE CONFIG
# ═══════════════════════════════════════════════════════════════
st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ═══════════════════════════════════════════════════════════════
#  GLOBAL CSS — Luxury Editorial Dark Theme
# ═══════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600;700&family=Syne:wght@400;500;600;700;800&family=JetBrains+Mono:wght@300;400;500&display=swap');

:root {
    --bg:          #0a0a0f;
    --bg2:         #0f0f1a;
    --bg3:         #13131f;
    --bg4:         #1a1a2e;
    --gold:        #f0c060;
    --gold2:       #e8a030;
    --teal:        #00d4aa;
    --teal2:       #00a882;
    --violet:      #a78bfa;
    --violet2:     #7c3aed;
    --rose:        #fb7185;
    --blue:        #60a5fa;
    --text:        #f0ece4;
    --text2:       #a09480;
    --text3:       #504840;
    --border:      rgba(240,192,96,0.12);
    --border2:     rgba(255,255,255,0.05);
    --glow-gold:   0 0 40px rgba(240,192,96,0.15);
    --glow-teal:   0 0 30px rgba(0,212,170,0.12);
}

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [class*="css"] {
    font-family: 'Syne', sans-serif !important;
    background: var(--bg) !important;
    color: var(--text) !important;
}

#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 0 !important; max-width: 100% !important; }

/* ── SIDEBAR ── */
section[data-testid="stSidebar"] > div {
    padding-top: 0 !important;
    height: 100vh;
    overflow-y: auto;
}
section[data-testid="stSidebar"] {
    background: var(--bg2) !important;
    border-right: 1px solid var(--border) !important;
    box-shadow: 4px 0 40px rgba(0,0,0,0.5) !important;
}

/* ── LOGO ── */
.logo-wrap {
    padding: 24px 20px 20px;
    border-bottom: 1px solid var(--border);
    position: relative;
    overflow: hidden;
}
.logo-wrap::before {
    content: '';
    position: absolute;
    top: -30px; left: -30px;
    width: 120px; height: 120px;
    background: radial-gradient(circle, rgba(240,192,96,0.08) 0%, transparent 70%);
    border-radius: 50%;
}
.logo-badge {
    width: 44px; height: 44px; border-radius: 14px;
    background: linear-gradient(135deg, rgba(240,192,96,0.2) 0%, rgba(232,160,48,0.08) 100%);
    border: 1px solid rgba(240,192,96,0.3);
    display: flex; align-items: center; justify-content: center;
    font-size: 20px; color: var(--gold);
    box-shadow: 0 0 20px rgba(240,192,96,0.1);
    margin-bottom: 12px;
}
.logo-name {
    font-family: 'Cormorant Garamond', serif !important;
    font-size: 26px; font-weight: 700; color: var(--gold);
    letter-spacing: -0.5px; line-height: 1;
    margin-bottom: 4px;
}
.logo-tag {
    font-size: 9px; font-weight: 600; color: var(--text3);
    letter-spacing: 2px; text-transform: uppercase;
}
.model-pill {
    display: inline-flex; align-items: center; gap: 6px;
    margin: 14px 20px 0;
    background: rgba(0,212,170,0.06);
    border: 1px solid rgba(0,212,170,0.2);
    border-radius: 20px; padding: 5px 12px;
    font-size: 10.5px; color: var(--teal);
    font-family: 'JetBrains Mono', monospace;
}
.model-dot {
    width: 6px; height: 6px; border-radius: 50%;
    background: var(--teal);
    box-shadow: 0 0 8px var(--teal);
    animation: pulse 2s infinite;
}
@keyframes pulse {
    0%,100% { opacity:1; transform:scale(1); }
    50%      { opacity:0.5; transform:scale(0.8); }
}

/* ── SIDEBAR SECTIONS ── */
.sb-section {
    font-size: 9px; font-weight: 700; color: var(--text3);
    letter-spacing: 2px; text-transform: uppercase;
    padding: 18px 20px 8px;
}

/* ── MODE RADIO ── */
div[data-testid="stRadio"] > label { display: none !important; }
div[data-testid="stRadio"] div[role="radiogroup"] {
    flex-direction: column !important; gap: 4px !important;
    padding: 0 14px;
}
div[data-testid="stRadio"] div[role="radiogroup"] label {
    background: transparent !important;
    border: 1px solid transparent !important;
    border-radius: 10px !important;
    padding: 9px 14px !important;
    font-size: 12.5px !important; color: var(--text2) !important;
    cursor: pointer !important; transition: all 0.2s !important;
    font-family: 'Syne', sans-serif !important;
}
div[data-testid="stRadio"] div[role="radiogroup"] label:hover {
    background: rgba(240,192,96,0.05) !important;
    color: var(--gold) !important;
}
div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) {
    background: rgba(240,192,96,0.08) !important;
    border-color: rgba(240,192,96,0.25) !important;
    color: var(--gold) !important;
}

/* ── TOPIC BUTTONS ── */
div[data-testid="stButton"] > button {
    width: 100% !important; text-align: left !important;
    background: transparent !important;
    border: 1px solid transparent !important;
    border-radius: 10px !important; color: var(--text2) !important;
    font-family: 'Syne', sans-serif !important; font-size: 12.5px !important;
    padding: 9px 14px !important; margin-bottom: 2px !important;
    transition: all 0.2s !important; justify-content: flex-start !important;
}
div[data-testid="stButton"] > button:hover {
    background: rgba(240,192,96,0.05) !important;
    border-color: rgba(240,192,96,0.15) !important;
    color: var(--gold) !important;
}

/* ── TOPBAR ── */
.topbar {
    background: linear-gradient(180deg, var(--bg2) 0%, rgba(15,15,26,0.95) 100%);
    border-bottom: 1px solid var(--border);
    padding: 16px 32px;
    display: flex; align-items: center; justify-content: space-between;
    position: sticky; top: 0; z-index: 100;
    backdrop-filter: blur(20px);
}
.topbar-left {}
.topbar-title {
    font-family: 'Cormorant Garamond', serif;
    font-size: 18px; font-weight: 600; color: var(--text);
    letter-spacing: -0.2px;
}
.topbar-sub { font-size: 10.5px; color: var(--text3); margin-top: 2px; letter-spacing: 0.5px; }
.topbar-right { display: flex; align-items: center; gap: 10px; }
.status-dot {
    width: 7px; height: 7px; border-radius: 50%;
    background: var(--teal); box-shadow: 0 0 10px var(--teal);
    animation: pulse 2s infinite;
}
.topbar-badge {
    font-family: 'JetBrains Mono', monospace; font-size: 10.5px;
    color: var(--teal); background: rgba(0,212,170,0.06);
    border: 1px solid rgba(0,212,170,0.2);
    border-radius: 8px; padding: 5px 12px;
    display: flex; align-items: center; gap: 7px;
}

/* ── CHAT AREA ── */
.chat-wrap { padding: 28px 32px; max-width: 900px; margin: 0 auto; }

.msg-row { display: flex; gap: 14px; margin-bottom: 22px; animation: fadeUp 0.3s ease; }
.msg-row.user { flex-direction: row-reverse; }

@keyframes fadeUp {
    from { opacity:0; transform:translateY(12px); }
    to   { opacity:1; transform:translateY(0); }
}

.avatar {
    width: 36px; height: 36px; border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    flex-shrink: 0; font-size: 15px;
}
.avatar.ai {
    background: linear-gradient(135deg, rgba(240,192,96,0.15), rgba(232,160,48,0.05));
    border: 1px solid rgba(240,192,96,0.3);
    color: var(--gold);
    box-shadow: 0 0 20px rgba(240,192,96,0.08);
}
.avatar.user {
    background: linear-gradient(135deg, rgba(167,139,250,0.15), rgba(124,58,237,0.05));
    border: 1px solid rgba(167,139,250,0.3);
    color: var(--violet); font-size: 11px; font-weight: 700;
}

.bubble {
    max-width: 78%; padding: 14px 18px;
    border-radius: 18px; font-size: 14px; line-height: 1.75;
}
.bubble.ai {
    background: var(--bg3);
    border: 1px solid var(--border2);
    border-bottom-left-radius: 4px;
    color: var(--text);
    box-shadow: 0 4px 24px rgba(0,0,0,0.3);
}
.bubble.user {
    background: linear-gradient(135deg, rgba(167,139,250,0.12), rgba(124,58,237,0.06));
    border: 1px solid rgba(167,139,250,0.2);
    border-bottom-right-radius: 4px;
    color: var(--text); text-align: right;
}

/* ── STEP BLOCKS ── */
.step-block {
    background: rgba(240,192,96,0.04);
    border: 1px solid rgba(240,192,96,0.12);
    border-left: 3px solid var(--gold);
    border-radius: 0 12px 12px 0;
    padding: 12px 16px; margin: 10px 0;
}
.step-label {
    font-size: 9px; font-weight: 700; color: var(--gold);
    text-transform: uppercase; letter-spacing: 2px; margin-bottom: 6px;
    font-family: 'JetBrains Mono', monospace;
}
.step-content { color: var(--text); font-size: 13.5px; line-height: 1.7; }

.answer-block {
    background: rgba(0,212,170,0.06);
    border: 1px solid rgba(0,212,170,0.2);
    border-left: 3px solid var(--teal);
    border-radius: 0 12px 12px 0;
    padding: 14px 16px; margin: 12px 0 4px;
}
.answer-label {
    font-size: 9px; font-weight: 700; color: var(--teal);
    text-transform: uppercase; letter-spacing: 2px; margin-bottom: 6px;
    font-family: 'JetBrains Mono', monospace;
}
.answer-content {
    color: var(--text); font-size: 16px; font-weight: 600;
    font-family: 'JetBrains Mono', monospace;
}

.practice-block {
    background: rgba(167,139,250,0.06);
    border: 1px solid rgba(167,139,250,0.18);
    border-left: 3px solid var(--violet);
    border-radius: 0 12px 12px 0;
    padding: 12px 16px; margin: 10px 0;
}
.practice-label {
    font-size: 9px; font-weight: 700; color: var(--violet);
    text-transform: uppercase; letter-spacing: 2px; margin-bottom: 6px;
    font-family: 'JetBrains Mono', monospace;
}

/* ── FORMULA CHIPS ── */
.chips-wrap { display: flex; flex-wrap: wrap; gap: 7px; padding: 16px 32px 4px; max-width: 900px; margin: 0 auto; }
.fchip {
    padding: 5px 13px; border-radius: 20px;
    background: var(--bg3); border: 1px solid var(--border2);
    font-size: 11px; color: var(--text2);
    font-family: 'JetBrains Mono', monospace;
    transition: all 0.2s;
}
.fchip:hover { border-color: var(--border); color: var(--gold); }

/* ── WELCOME SCREEN ── */
.welcome-wrap {
    display: flex; flex-direction: column; align-items: center;
    padding: 70px 20px 40px; text-align: center;
}
.welcome-orb {
    width: 90px; height: 90px; border-radius: 28px;
    background: linear-gradient(135deg, rgba(240,192,96,0.15), rgba(232,160,48,0.04));
    border: 1px solid rgba(240,192,96,0.25);
    display: flex; align-items: center; justify-content: center;
    font-size: 38px; margin-bottom: 20px;
    box-shadow: 0 0 60px rgba(240,192,96,0.08), inset 0 1px 0 rgba(240,192,96,0.1);
    position: relative;
}
.welcome-orb::after {
    content: '';
    position: absolute; inset: -8px;
    border-radius: 34px;
    border: 1px solid rgba(240,192,96,0.06);
}
.welcome-title {
    font-family: 'Cormorant Garamond', serif;
    font-size: 38px; font-weight: 600; color: var(--text);
    letter-spacing: -0.5px; margin-bottom: 10px;
}
.welcome-title span { color: var(--gold); }
.welcome-sub {
    font-size: 14px; color: var(--text2); max-width: 460px;
    line-height: 1.7; margin-bottom: 40px;
}
.powered-tag {
    display: inline-flex; align-items: center; gap: 8px;
    background: rgba(0,212,170,0.06); border: 1px solid rgba(0,212,170,0.15);
    border-radius: 20px; padding: 6px 14px;
    font-size: 11px; color: var(--teal); margin-bottom: 40px;
    font-family: 'JetBrains Mono', monospace;
}

/* ── QUICK CARDS ── */
.qgrid { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 12px; width: 100%; max-width: 780px; }
.qcard {
    background: var(--bg3);
    border: 1px solid var(--border2);
    border-radius: 16px; padding: 16px;
    transition: all 0.25s; cursor: pointer;
    position: relative; overflow: hidden;
}
.qcard::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(240,192,96,0.3), transparent);
    opacity: 0; transition: opacity 0.25s;
}
.qcard:hover { border-color: var(--border); transform: translateY(-2px); box-shadow: 0 8px 32px rgba(0,0,0,0.4); }
.qcard:hover::before { opacity: 1; }
.qcard-icon { font-size: 22px; margin-bottom: 10px; }
.qcard-title { font-size: 13px; font-weight: 600; color: var(--text); margin-bottom: 4px; }
.qcard-desc { font-size: 11.5px; color: var(--text2); line-height: 1.5; }

/* ── CHAT INPUT ── */
div[data-testid="stChatInput"] {
    background: var(--bg3) !important;
    border: 1px solid rgba(240,192,96,0.2) !important;
    border-radius: 16px !important;
    box-shadow: 0 0 30px rgba(240,192,96,0.05) !important;
    transition: border-color 0.2s !important;
}
div[data-testid="stChatInput"]:focus-within {
    border-color: rgba(240,192,96,0.4) !important;
    box-shadow: 0 0 40px rgba(240,192,96,0.08) !important;
}
div[data-testid="stChatInput"] textarea {
    color: var(--text) !important;
    font-family: 'Syne', sans-serif !important;
    font-size: 14px !important;
    background: transparent !important;
}
div[data-testid="stChatInput"] textarea::placeholder { color: var(--text3) !important; }
div[data-testid="stChatInput"] button {
    background: linear-gradient(135deg, var(--gold), var(--gold2)) !important;
    border-radius: 10px !important; color: #000 !important;
}

/* ── CLEAR BUTTON ── */
.clear-wrap div[data-testid="stButton"] > button {
    background: transparent !important;
    border: 1px solid rgba(255,255,255,0.05) !important;
    color: var(--text3) !important; font-size: 11.5px !important;
    border-radius: 10px !important; padding: 8px !important;
    margin: 0 4px;
}
.clear-wrap div[data-testid="stButton"] > button:hover {
    border-color: rgba(251,113,133,0.3) !important;
    color: var(--rose) !important;
    background: rgba(251,113,133,0.05) !important;
}

/* ── API KEY INPUT ── */
div[data-testid="stTextInput"] input {
    background: var(--bg3) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
    border-radius: 10px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 12px !important;
}
div[data-testid="stTextInput"] label {
    color: var(--text2) !important; font-size: 11px !important;
}

/* ── SCROLLBAR ── */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(240,192,96,0.15); border-radius: 4px; }

/* ── STREAMING ANIMATION ── */
@keyframes blink {
    0%,100% { opacity:1; } 50% { opacity:0; }
}
.cursor { animation: blink 0.8s infinite; color: var(--gold); }

/* ── DIVIDER ── */
.section-div {
    border: none; border-top: 1px solid var(--border2);
    margin: 8px 0;
}

/* ── THINKING INDICATOR ── */
.thinking-dots span {
    display: inline-block;
    width: 6px; height: 6px; border-radius: 50%;
    background: var(--gold); margin: 0 2px;
    animation: bounce 1.2s infinite;
}
.thinking-dots span:nth-child(2) { animation-delay: 0.2s; }
.thinking-dots span:nth-child(3) { animation-delay: 0.4s; }
@keyframes bounce {
    0%,100% { transform:translateY(0); opacity:0.4; }
    50%      { transform:translateY(-5px); opacity:1; }
}
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
#  TOPICS
# ═══════════════════════════════════════════════════════════════
TOPICS = [
    {"id": "real",      "name": "Real Numbers",                 "icon": "∞",  "formulas": ["HCF×LCM = a×b", "a = bq+r", "√2 is irrational"]},
    {"id": "poly",      "name": "Polynomials",                  "icon": "∫",  "formulas": ["α+β = −b/a", "αβ = c/a", "α+β+γ = −b/a"]},
    {"id": "linear",    "name": "Linear Equations",             "icon": "=",  "formulas": ["a₁/a₂ ≠ b₁/b₂", "Substitution", "Elimination"]},
    {"id": "quad",      "name": "Quadratic Equations",          "icon": "x²", "formulas": ["x=(−b±√D)/2a", "D=b²−4ac", "D>0 / D=0 / D<0"]},
    {"id": "ap",        "name": "Arithmetic Progressions",      "icon": "AP", "formulas": ["aₙ=a+(n−1)d", "Sₙ=n/2[2a+(n−1)d]", "Sₙ=n/2(a+l)"]},
    {"id": "tri",       "name": "Triangles",                    "icon": "△",  "formulas": ["AA similarity", "SAS similarity", "a²+b²=c²"]},
    {"id": "coord",     "name": "Coordinate Geometry",          "icon": "XY", "formulas": ["d=√(Δx²+Δy²)", "Midpoint formula", "Section formula"]},
    {"id": "trig",      "name": "Trigonometry",                 "icon": "θ",  "formulas": ["sin²θ+cos²θ=1", "1+tan²θ=sec²θ", "tanθ=sinθ/cosθ"]},
    {"id": "apptrig",   "name": "Applications of Trig",        "icon": "⊿",  "formulas": ["tanθ=h/d", "Angle of elevation", "Angle of depression"]},
    {"id": "circles",   "name": "Circles",                      "icon": "○",  "formulas": ["Tangent⊥radius", "PA=PB", "∠PAB=∠PBA"]},
    {"id": "arCircle",  "name": "Areas Related to Circles",     "icon": "◔",  "formulas": ["Area=πr²", "Arc=(θ/360)×2πr", "Sector area formula"]},
    {"id": "surface",   "name": "Surface Areas & Volumes",      "icon": "◻",  "formulas": ["Cylinder: 2πrh", "Cone: πrl", "Sphere: 4πr²"]},
    {"id": "stats",     "name": "Statistics",                   "icon": "〜",  "formulas": ["Mean=Σfx/Σf", "Median formula", "Mode formula"]},
    {"id": "prob",      "name": "Probability",                  "icon": "?",  "formulas": ["P(E)=n(E)/n(S)", "P(E)+P(Ē)=1", "0≤P(E)≤1"]},
]

QUICK_ASKS = [
    {"icon": "∞",  "title": "Real Numbers",            "desc": "HCF, LCM, Euclid's algorithm",
     "q": "Find HCF and LCM of 96 and 72 using Euclid's division algorithm. Show all steps."},
    {"icon": "x²", "title": "Quadratic Equations",     "desc": "Factorisation, formula, discriminant",
     "q": "Solve 2x² - 7x + 3 = 0 using both factorisation and the quadratic formula."},
    {"icon": "AP", "title": "Arithmetic Progressions", "desc": "nth term, sum of terms",
     "q": "Find the 20th term and sum of first 20 terms of AP: 3, 7, 11, 15..."},
    {"icon": "△",  "title": "Triangles",               "desc": "Pythagoras & similarity",
     "q": "A ladder 10m long rests against a wall. Its foot is 6m from the wall. Find how high it reaches."},
    {"icon": "θ",  "title": "Trigonometry",            "desc": "Heights & distances",
     "q": "From a point 30m from a tower, the angle of elevation is 30°. Find the height of the tower."},
    {"icon": "?",  "title": "Probability",             "desc": "Classical probability",
     "q": "A die is thrown. Find probability of: (i) prime number (ii) even number (iii) multiple of 3."},
]

# ═══════════════════════════════════════════════════════════════
#  SESSION STATE
# ═══════════════════════════════════════════════════════════════
for key, val in [
    ("messages",      []),
    ("current_topic", None),
    ("mode",          "Step-by-step"),
    ("pending_q",     None),
    ("api_key",       ""),
]:
    if key not in st.session_state:
        st.session_state[key] = val

# ═══════════════════════════════════════════════════════════════
#  SYSTEM PROMPT
# ═══════════════════════════════════════════════════════════════
def build_system_prompt() -> str:
    topic = st.session_state.current_topic
    mode  = st.session_state.mode

    topic_ctx = (f"The student is currently studying: {topic['name']} (Class 10 CBSE)."
                 if topic else "The student is studying Class 10 CBSE Mathematics.")

    mode_instructions = {
        "Step-by-step": (
            "MODE: STEP-BY-STEP SOLVING\n"
            "- Solve completely. Label every step: 'Step 1:', 'Step 2:', etc.\n"
            "- State the formula BEFORE substituting values.\n"
            "- End with exactly: 'Answer: [final result with units]'.\n"
            "- Verify the answer when possible."
        ),
        "Concept": (
            "MODE: CONCEPT EXPLANATION\n"
            "- Give a clear, engaging definition.\n"
            "- List all key formulas with brief explanations.\n"
            "- Provide one fully worked example.\n"
            "- Mention 2-3 common mistakes students make."
        ),
        "Practice": (
            "MODE: PRACTICE PROBLEMS\n"
            "- Generate exactly 3 practice problems labeled 'Problem 1:', 'Problem 2:', 'Problem 3:'\n"
            "- Increase difficulty gradually.\n"
            "- After each problem, provide a complete step-by-step solution.\n"
            "- Show the final answer clearly."
        ),
    }

    return f"""You are MathSage, an expert, patient, and encouraging Class 10 CBSE Mathematics tutor powered by Google Gemini.

{topic_ctx}

{mode_instructions.get(mode, mode_instructions['Step-by-step'])}

GENERAL RULES:
1. Write all formulas clearly using proper mathematical notation.
2. Show every calculation — never skip steps.
3. Use π = 3.14 or 22/7 and always specify which you're using.
4. Keep language simple, warm, and suitable for a 15-year-old student.
5. If the question is unclear, state your assumption then solve.
6. Always encourage the student at the end with a motivating line.
7. Cover ALL Class 10 CBSE topics: Real Numbers, Polynomials, Linear Equations,
   Quadratic Equations, AP, Triangles, Coordinate Geometry, Trigonometry,
   Applications of Trigonometry, Circles, Constructions, Areas Related to Circles,
   Surface Areas and Volumes, Statistics, Probability.
8. Format answers clearly with proper structure."""


# ═══════════════════════════════════════════════════════════════
#  GEMINI STREAMING
# ═══════════════════════════════════════════════════════════════
def stream_gemini(api_key: str, system: str, history: list) -> str:
    genai.configure(api_key=GEMINI_API_KEY)

    model = genai.GenerativeModel(
        model_name=MODEL_NAME,
        system_instruction=system,
        generation_config=genai.GenerationConfig(
            temperature=TEMPERATURE,
            max_output_tokens=MAX_TOKENS,
        )
    )

    # Convert history to Gemini format
    gemini_history = []
    for msg in history[:-1]:  # all except last
        gemini_history.append({
            "role": "user" if msg["role"] == "user" else "model",
            "parts": [msg["content"]]
        })

    chat = model.start_chat(history=gemini_history)

    # Stream response
    full_text = ""
    stream_box = st.empty()

    response = chat.send_message(history[-1]["content"], stream=True)

    for chunk in response:
        token = chunk.text
        full_text += token

        escaped = _esc(full_text)
        stream_box.markdown(
            f"""<div class="msg-row">
                <div class="avatar ai">✦</div>
                <div class="bubble ai" style="
                    font-family:'JetBrains Mono',monospace;
                    font-size:13px; color:#a09480; white-space:pre-wrap; line-height:1.7;
                ">{escaped}<span class="cursor">▌</span></div>
            </div>""",
            unsafe_allow_html=True,
        )

    stream_box.empty()
    return full_text


# ═══════════════════════════════════════════════════════════════
#  RESPONSE FORMATTER
# ═══════════════════════════════════════════════════════════════
def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def _fmt_inline(text: str) -> str:
    text = _esc(text)
    text = re.sub(r"`([^`]+)`",     r'<code style="font-family:JetBrains Mono,monospace;font-size:12px;background:rgba(240,192,96,0.08);border-radius:4px;padding:1px 6px;color:#f0c060;">\1</code>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r'<strong style="color:#f0ece4;">\1</strong>', text)
    text = re.sub(r"\*(.+?)\*",     r'<em style="color:#a09480;">\1</em>', text)
    text = re.sub(r"_([^_]+)_",     r'<em style="color:#a09480;">\1</em>', text)
    return text

def format_ai_response(raw: str) -> str:
    lines = raw.split("\n")
    out   = []
    i     = 0
    while i < len(lines):
        line = lines[i]

        # Code block
        if line.strip().startswith("```"):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(_esc(lines[i]))
                i += 1
            out.append(
                '<pre style="background:rgba(0,0,0,.5);border:1px solid rgba(240,192,96,0.1);'
                'border-radius:12px;padding:14px 16px;overflow-x:auto;margin:10px 0;'
                'font-family:JetBrains Mono,monospace;font-size:12.5px;color:#a09480;">' +
                "\n".join(code_lines) + "</pre>"
            )
            i += 1
            continue

        # Step N:
        sm = re.match(r"^(Step\s*\d+\s*[:.)]?)\s*(.*)", line, re.IGNORECASE)
        if sm:
            body = _fmt_inline(sm.group(2))
            j = i + 1
            while (j < len(lines) and lines[j].strip() != "" and
                   not re.match(r"^(Step\s*\d+|Answer|Result|Therefore|∴|Problem\s*\d+|Practice)", lines[j], re.I) and
                   not lines[j].startswith("#") and not lines[j].startswith("```")):
                body += " " + _fmt_inline(lines[j].strip())
                j += 1
            i = j
            out.append(
                f'<div class="step-block">'
                f'<div class="step-label">{_esc(sm.group(1))}</div>'
                f'<div class="step-content">{body}</div></div>'
            )
            continue

        # Answer
        am = re.match(r"^(Answer|Result|Therefore|∴)[:\s](.*)", line, re.IGNORECASE)
        if am:
            out.append(
                f'<div class="answer-block">'
                f'<div class="answer-label">✓ Answer</div>'
                f'<div class="answer-content">{_fmt_inline(am.group(2))}</div></div>'
            )
            i += 1; continue

        # Problem N
        pm = re.match(r"^(Practice Problem|Problem|Question)\s*(\d+)[:.]\s*(.*)", line, re.IGNORECASE)
        if pm:
            out.append(
                f'<div class="practice-block">'
                f'<div class="practice-label">Problem {pm.group(2)}</div>'
                f'{_fmt_inline(pm.group(3))}</div>'
            )
            i += 1; continue

        # Headings
        if line.startswith("### "):
            out.append(f'<div style="font-family:Cormorant Garamond,serif;font-size:17px;font-weight:600;color:#f0ece4;margin:14px 0 6px;">{_fmt_inline(line[4:])}</div>')
            i += 1; continue
        if line.startswith("## "):
            out.append(f'<div style="font-family:Cormorant Garamond,serif;font-size:19px;font-weight:600;color:#f0c060;margin:16px 0 7px;">{_fmt_inline(line[3:])}</div>')
            i += 1; continue
        if line.startswith("# "):
            out.append(f'<div style="font-family:Cormorant Garamond,serif;font-size:22px;font-weight:700;color:#f0c060;margin:18px 0 8px;">{_fmt_inline(line[2:])}</div>')
            i += 1; continue

        # HR
        if re.match(r"^---+$", line.strip()):
            out.append('<hr class="section-div">')
            i += 1; continue

        # Bullets
        if re.match(r"^[*\-•]\s+", line):
            items = []
            while i < len(lines) and re.match(r"^[*\-•]\s+", lines[i]):
                items.append(f'<li style="margin:6px 0;font-size:13.5px;color:#d0ccc4;">{_fmt_inline(re.sub(r"^[*-•]\s+","",lines[i]))}</li>')
                i += 1
            out.append('<ul style="padding-left:20px;margin:8px 0;">' + "".join(items) + "</ul>")
            continue

        # Numbered list
        if re.match(r"^\d+\.\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i]):
                items.append(f'<li style="margin:6px 0;font-size:13.5px;color:#d0ccc4;">{_fmt_inline(re.sub(r"^\d+\.\s+","",lines[i]))}</li>')
                i += 1
            out.append('<ol style="padding-left:20px;margin:8px 0;">' + "".join(items) + "</ol>")
            continue

        if line.strip() == "":
            if out and not out[-1].endswith("</div>") and not out[-1].endswith("</ul>") and not out[-1].endswith("</ol>"):
                out.append("<br>")
            i += 1; continue

        out.append(_fmt_inline(line) + "<br>")
        i += 1

    return re.sub(r"(<br>){3,}", "<br><br>", "".join(out))

def render_message(role: str, content: str) -> str:
    if role == "user":
        safe = content.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace("\n","<br>")
        return (f'<div class="msg-row user">'
                f'<div class="avatar user">YOU</div>'
                f'<div class="bubble user">{safe}</div></div>')
    return (f'<div class="msg-row">'
            f'<div class="avatar ai">✦</div>'
            f'<div class="bubble ai">{format_ai_response(content)}</div></div>')


# ═══════════════════════════════════════════════════════════════
#  SIDEBAR
# ═══════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown(f"""
    <div class="logo-wrap">
        <div class="logo-badge">{APP_ICON}</div>
        <div class="logo-name">{APP_NAME}</div>
        <div class="logo-tag">{APP_TAGLINE}</div>
    </div>
    <div class="model-pill">
        <div class="model-dot"></div>
        Gemini · {MODEL_NAME}
    </div>
    """, unsafe_allow_html=True)

    # Mode
    st.markdown('<div class="sb-section" style="margin-top:16px;">⚙ Mode</div>', unsafe_allow_html=True)
    mode = st.radio(
        "Mode",
        ["Step-by-step", "Concept", "Practice"],
        index=["Step-by-step","Concept","Practice"].index(st.session_state.mode),
        label_visibility="collapsed",
    )
    if mode != st.session_state.mode:
        st.session_state.mode = mode

    # Topics
    st.markdown('<div class="sb-section">📚 Chapters</div>', unsafe_allow_html=True)
    for t in TOPICS:
        if st.button(f"{t['icon']}  {t['name']}", key=f"topic_{t['id']}"):
            st.session_state.current_topic = t

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="clear-wrap">', unsafe_allow_html=True)
    if st.button("🗑  Clear chat", key="clear"):
        st.session_state.messages = []
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
#  MAIN AREA
# ═══════════════════════════════════════════════════════════════
topic = st.session_state.current_topic
mode  = st.session_state.mode

mode_labels = {"Step-by-step": "Step-by-step", "Concept": "Concept", "Practice": "Practice"}
top_title = topic["name"] if topic else "Welcome to MathSage"
top_sub   = f"Class 10 · CBSE · {mode_labels.get(mode, mode)}" if topic else "Class 10 Mathematics · CBSE Board"

st.markdown(f"""
<div class="topbar">
    <div class="topbar-left">
        <div class="topbar-title">{top_title}</div>
        <div class="topbar-sub">{top_sub}</div>
    </div>
    <div class="topbar-right">
        <div class="topbar-badge">
            <div class="status-dot"></div>
            Gemini · {MODEL_NAME}
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Formula chips
if topic and topic.get("formulas"):
    chips = "".join(f'<span class="fchip">{f}</span>' for f in topic["formulas"])
    st.markdown(f'<div class="chips-wrap">{chips}</div>', unsafe_allow_html=True)

# Welcome screen
if not st.session_state.messages:
    st.markdown("""
    <div class="welcome-wrap">
        <div class="welcome-orb">✦</div>
        <div class="welcome-title">Your <span>Class 10</span> Math Tutor</div>
        <div class="welcome-sub">
            Ask any question from the CBSE syllabus. Get step-by-step solutions,
            concept explanations, and practice problems — powered by Google Gemini.
        </div>
        <div class="powered-tag">
            ⚡ Powered by Google Gemini AI
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Quick ask grid
    st.markdown('<div style="display:flex;justify-content:center;padding:0 32px 32px;">', unsafe_allow_html=True)
    st.markdown('<div class="qgrid">', unsafe_allow_html=True)

    cols = st.columns(3)
    for idx, qa in enumerate(QUICK_ASKS):
        with cols[idx % 3]:
            st.markdown(f"""
            <div class="qcard">
                <div class="qcard-icon">{qa['icon']}</div>
                <div class="qcard-title">{qa['title']}</div>
                <div class="qcard-desc">{qa['desc']}</div>
            </div>""", unsafe_allow_html=True)
            if st.button("Try →", key=f"quick_{idx}"):
                st.session_state.pending_q = qa["q"]
                st.rerun()

    st.markdown('</div></div>', unsafe_allow_html=True)

# Chat history
if st.session_state.messages:
    chat_html = "".join(render_message(m["role"], m["content"]) for m in st.session_state.messages)
    st.markdown(f'<div class="chat-wrap">{chat_html}</div>', unsafe_allow_html=True)

# Placeholder for streaming
response_ph = st.empty()

# ═══════════════════════════════════════════════════════════════
#  CHAT INPUT
# ═══════════════════════════════════════════════════════════════
placeholder = f"Ask about {topic['name']}…" if topic else "Ask any Class 10 math question…"
user_input = st.chat_input(placeholder)

if st.session_state.pending_q and not user_input:
    user_input = st.session_state.pending_q
    st.session_state.pending_q = None

# ═══════════════════════════════════════════════════════════════
#  PROCESS
# ═══════════════════════════════════════════════════════════════
if user_input and user_input.strip():
    if not GEMINI_API_KEY or GEMINI_API_KEY == "PASTE_YOUR_KEY_HERE":
        st.error("⚠️ Please open mathsage.py and paste your Gemini API key into the GEMINI_API_KEY variable at the top of the file. Get a free key at https://aistudio.google.com/app/apikey")
        st.stop()

    q = user_input.strip()
    st.session_state.messages.append({"role": "user", "content": q})

    # Show user message immediately
    st.markdown(f'<div class="chat-wrap">{render_message("user", q)}</div>', unsafe_allow_html=True)

    # Thinking indicator
    with response_ph.container():
        st.markdown("""
        <div class="chat-wrap">
        <div class="msg-row">
            <div class="avatar ai">✦</div>
            <div class="bubble ai" style="display:flex;align-items:center;gap:8px;padding:16px 20px;">
                <span style="font-size:12px;color:#604840;">Thinking</span>
                <div class="thinking-dots">
                    <span></span><span></span><span></span>
                </div>
            </div>
        </div>
        </div>""", unsafe_allow_html=True)

    response_ph.empty()

    history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages]
    system_prompt = build_system_prompt()

    try:
        full_text = stream_gemini(GEMINI_API_KEY, system_prompt, history)
    except Exception as e:
        err = str(e)
        if "API_KEY" in err.upper() or "api key" in err.lower():
            full_text = "❌ **Invalid API Key** — Please check your Gemini API key in the sidebar.\n\nGet your key at [aistudio.google.com](https://aistudio.google.com)"
        else:
            full_text = f"❌ **Error**: {err}\n\nPlease check your API key and try again."

    st.session_state.messages.append({"role": "assistant", "content": full_text})
    st.markdown(f'<div class="chat-wrap">{render_message("assistant", full_text)}</div>', unsafe_allow_html=True)
    st.rerun()