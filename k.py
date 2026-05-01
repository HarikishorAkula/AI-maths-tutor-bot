import streamlit as st
import ollama
import re

# ╔══════════════════════════════════════════════════════════════════╗
#  🔧 MODIFICATION ZONE 1 — APP IDENTITY
#  Change app name, icon, page title here
# ╚══════════════════════════════════════════════════════════════════╝
APP_NAME    = "MathSage"
APP_ICON    = "∑"
APP_TAGLINE = "Class 10 · CBSE · AI Tutor"
PAGE_TITLE  = "MathSage – Class 10 AI Tutor"

# ╔══════════════════════════════════════════════════════════════════╗
#  🔧 MODIFICATION ZONE 2 — OLLAMA MODEL
#  Switch model by changing MODEL_NAME below.
#  Run `ollama list` in terminal to see your installed models.
#
#  Examples:
#    "llama3.1:8b"      ← default (fast, good quality)
#    "llama3.1:70b"     ← bigger, smarter, slower
#    "mistral:7b"       ← alternative fast model
#    "gemma2:9b"        ← Google Gemma 2
#    "phi3:mini"        ← Microsoft Phi-3 (very fast)
#    "qwen2:7b"         ← Alibaba Qwen2
#    "deepseek-r1:8b"   ← DeepSeek reasoning model
#
#  To pull a new model:  ollama pull llama3.1:70b
# ╚══════════════════════════════════════════════════════════════════╝
MODEL_NAME = "llama3.1:8b"

# ╔══════════════════════════════════════════════════════════════════╗
#  🔧 MODIFICATION ZONE 3 — OLLAMA SERVER URL
#  Default is localhost. Change if Ollama runs on a remote machine.
#  Example: "http://192.168.1.100:11434"
# ╚══════════════════════════════════════════════════════════════════╝
OLLAMA_HOST = "http://localhost:11434"

# ╔══════════════════════════════════════════════════════════════════╗
#  🔧 MODIFICATION ZONE 4 — GENERATION PARAMS
#  Tune these to change how the model responds.
#
#  temperature : 0.0 = deterministic, 1.0 = creative (default 0.7)
#  top_p       : nucleus sampling cutoff (default 0.9)
#  max_tokens  : max response length in tokens (default 1500)
# ╚══════════════════════════════════════════════════════════════════╝
TEMPERATURE = 0.7
TOP_P       = 0.9
MAX_TOKENS  = 1500

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
#  GLOBAL CSS  (UI only — safe to skip reading)
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@500;700&family=DM+Sans:wght@300;400;500&family=DM+Mono:wght@400;500&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif !important; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 0 !important; max-width: 100% !important; }
section[data-testid="stSidebar"] > div { padding-top: 0 !important; }
section[data-testid="stSidebar"] {
    background: #111111 !important;
    border-right: 1px solid rgba(255,255,255,0.07) !important;
}
.logo-area {
    padding: 22px 20px 16px;
    border-bottom: 1px solid rgba(255,255,255,0.07);
    margin-bottom: 8px;
}
.logo-row { display: flex; align-items: center; gap: 10px; margin-bottom: 4px; }
.logo-icon {
    width: 36px; height: 36px; border-radius: 10px;
    background: rgba(232,184,75,0.12); border: 1px solid rgba(232,184,75,0.25);
    display: flex; align-items: center; justify-content: center;
    font-size: 17px; color: #e8b84b;
}
.logo-title {
    font-family: 'Playfair Display', serif !important;
    font-size: 20px; font-weight: 700; color: #e8b84b; letter-spacing: -0.2px;
}
.logo-sub { font-size: 10px; color: #444; letter-spacing: 1px; text-transform: uppercase; padding-left: 46px; }
.sidebar-section-label {
    font-size: 9.5px; font-weight: 500; color: #444;
    letter-spacing: 1.2px; text-transform: uppercase; padding: 14px 20px 6px;
}
.model-badge {
    margin: 0 14px 10px;
    background: rgba(82,183,122,0.08);
    border: 1px solid rgba(82,183,122,0.2);
    border-radius: 8px; padding: 8px 12px;
    font-size: 11px; color: #52b77a;
    font-family: 'DM Mono', monospace;
}
div[data-testid="stButton"] > button {
    width: 100% !important; text-align: left !important;
    background: transparent !important; border: 1px solid transparent !important;
    border-radius: 8px !important; color: #888 !important;
    font-family: 'DM Sans', sans-serif !important; font-size: 13px !important;
    padding: 8px 11px !important; margin-bottom: 1px !important;
    transition: all 0.15s !important; justify-content: flex-start !important;
}
div[data-testid="stButton"] > button:hover {
    background: rgba(255,255,255,0.04) !important;
    color: #ede9e3 !important; border-color: transparent !important;
}
div[data-testid="stRadio"] > label { font-size: 11px !important; color: #666 !important; }
div[data-testid="stRadio"] div[role="radiogroup"] {
    flex-direction: row !important; gap: 8px !important; flex-wrap: wrap;
}
div[data-testid="stRadio"] div[role="radiogroup"] label {
    background: #1a1a1a !important; border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 20px !important; padding: 5px 14px !important;
    font-size: 12px !important; color: #888 !important; cursor: pointer !important;
}
div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) {
    background: rgba(91,155,213,0.1) !important;
    border-color: rgba(91,155,213,0.3) !important; color: #5b9bd5 !important;
}
.topbar {
    background: #111; border-bottom: 1px solid rgba(255,255,255,0.07);
    padding: 14px 28px; display: flex; align-items: center;
    justify-content: space-between; position: sticky; top: 0; z-index: 100;
}
.topbar-title { font-size: 14px; font-weight: 500; color: #ede9e3; }
.topbar-sub { font-size: 11px; color: #444; margin-top: 2px; }
.topbar-model {
    font-family: 'DM Mono', monospace; font-size: 11px;
    color: #52b77a; background: rgba(82,183,122,0.08);
    border: 1px solid rgba(82,183,122,0.2); border-radius: 6px;
    padding: 4px 10px;
}
.msg-ai, .msg-user {
    display: flex; gap: 12px; margin: 0 0 18px;
    animation: msgIn 0.22s ease;
}
@keyframes msgIn {
    from { opacity:0; transform:translateY(8px); }
    to   { opacity:1; transform:translateY(0); }
}
.msg-user { flex-direction: row-reverse; }
.avatar-ai, .avatar-user {
    width: 34px; height: 34px; border-radius: 11px;
    display: flex; align-items: center; justify-content: center;
    flex-shrink: 0; font-size: 14px;
}
.avatar-ai { background: rgba(232,184,75,0.12); border: 1px solid rgba(232,184,75,0.25); color: #e8b84b; }
.avatar-user { background: rgba(91,155,213,0.1); border: 1px solid rgba(91,155,213,0.25); color: #5b9bd5; font-size: 11px; font-weight: 500; }
.bubble-ai, .bubble-user {
    max-width: 76%; padding: 13px 17px;
    border-radius: 16px; font-size: 14px; line-height: 1.7;
}
.bubble-ai { background: #1a1a1a; border: 1px solid rgba(255,255,255,0.07); border-bottom-left-radius: 4px; color: #ede9e3; }
.bubble-user { background: rgba(91,155,213,0.1); border: 1px solid rgba(91,155,213,0.2); border-bottom-right-radius: 4px; color: #ede9e3; text-align: right; }
.step-block {
    background: rgba(232,184,75,0.05); border: 1px solid rgba(232,184,75,0.15);
    border-left: 3px solid #e8b84b; border-radius: 0 10px 10px 0;
    padding: 11px 14px; margin: 10px 0;
}
.step-label { font-size: 9.5px; font-weight: 500; color: #e8b84b; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 5px; font-family: 'DM Mono', monospace; }
.step-content { color: #ede9e3; font-size: 13.5px; line-height: 1.65; }
.answer-block {
    background: rgba(82,183,122,0.08); border: 1px solid rgba(82,183,122,0.25);
    border-left: 3px solid #52b77a; border-radius: 0 10px 10px 0;
    padding: 12px 14px; margin: 12px 0 4px;
}
.answer-label { font-size: 9.5px; font-weight: 500; color: #52b77a; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 5px; font-family: 'DM Mono', monospace; }
.answer-content { color: #ede9e3; font-size: 15px; font-weight: 500; font-family: 'DM Mono', monospace; }
.practice-block {
    background: rgba(155,127,212,0.08); border: 1px solid rgba(155,127,212,0.2);
    border-left: 3px solid #9b7fd4; border-radius: 0 10px 10px 0;
    padding: 11px 14px; margin: 10px 0;
}
.practice-label { font-size: 9.5px; font-weight: 500; color: #9b7fd4; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 5px; font-family: 'DM Mono', monospace; }
.chip-row { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }
.chip {
    display: inline-block; padding: 4px 11px; border-radius: 20px;
    background: #1a1a1a; border: 1px solid rgba(255,255,255,0.08);
    font-size: 11.5px; color: #888; font-family: 'DM Mono', monospace;
}
.welcome-wrap {
    display: flex; flex-direction: column; align-items: center;
    padding: 60px 20px 30px; text-align: center; gap: 14px;
}
.welcome-badge {
    width: 72px; height: 72px; border-radius: 22px;
    background: rgba(232,184,75,0.12); border: 1px solid rgba(232,184,75,0.25);
    display: flex; align-items: center; justify-content: center;
    font-size: 32px; margin: 0 auto 6px;
}
.welcome-title { font-family: 'Playfair Display', serif; font-size: 28px; color: #ede9e3; font-weight: 500; }
.welcome-sub { font-size: 14px; color: #666; max-width: 400px; line-height: 1.65; }
.quick-card {
    background: #1a1a1a; border: 1px solid rgba(255,255,255,0.07);
    border-radius: 12px; padding: 14px 16px; text-align: left;
}
.qc-icon { font-size: 20px; margin-bottom: 7px; }
.qc-title { font-size: 13px; font-weight: 500; color: #ede9e3; margin-bottom: 3px; }
.qc-desc  { font-size: 11.5px; color: #666; line-height: 1.4; }
div[data-testid="stChatInput"] {
    background: #1a1a1a !important; border: 1px solid rgba(255,255,255,0.09) !important;
    border-radius: 14px !important;
}
div[data-testid="stChatInput"] textarea { color: #ede9e3 !important; font-family: 'DM Sans', sans-serif !important; font-size: 14px !important; background: transparent !important; }
div[data-testid="stChatInput"] textarea::placeholder { color: #444 !important; }
div[data-testid="stChatInput"] button { background: #e8b84b !important; border-radius: 9px !important; color: #000 !important; }
.clear-btn > button {
    background: transparent !important; border: 1px solid rgba(255,255,255,0.07) !important;
    color: #444 !important; font-size: 12px !important; width: 100% !important;
    border-radius: 8px !important; padding: 8px !important;
}
.clear-btn > button:hover { border-color: rgba(217,107,107,0.4) !important; color: #d96b6b !important; }
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.07); border-radius: 4px; }
</style>
""", unsafe_allow_html=True)

# ╔══════════════════════════════════════════════════════════════════╗
#  🔧 MODIFICATION ZONE 5 — TOPICS & FORMULAS
#  Add, remove, or rename chapters.
#  Each topic needs: id, name, icon, formulas (list of strings)
# ╚══════════════════════════════════════════════════════════════════╝
TOPICS = [
    {"id": "real",      "name": "Real Numbers",                 "icon": "∞",  "formulas": ["HCF×LCM = a×b", "a = bq+r", "√2 irrational"]},
    {"id": "poly",      "name": "Polynomials",                  "icon": "∫",  "formulas": ["α+β = −b/a", "αβ = c/a", "α+β+γ = −b/a"]},
    {"id": "linear",    "name": "Linear Equations (2 vars)",    "icon": "=",  "formulas": ["a₁/a₂ ≠ b₁/b₂ (unique)", "Cross-multiply", "Substitution"]},
    {"id": "quad",      "name": "Quadratic Equations",          "icon": "x²", "formulas": ["x=(−b±√D)/2a", "D=b²−4ac", "D>0 real | D=0 equal | D<0 no real"]},
    {"id": "ap",        "name": "Arithmetic Progressions",      "icon": "AP", "formulas": ["aₙ=a+(n−1)d", "Sₙ=n/2[2a+(n−1)d]", "Sₙ=n/2(a+l)"]},
    {"id": "tri",       "name": "Triangles",                    "icon": "△",  "formulas": ["AA similarity", "SAS similarity", "a²+b²=c²"]},
    {"id": "coord",     "name": "Coordinate Geometry",          "icon": "XY", "formulas": ["d=√((x₂-x₁)²+(y₂-y₁)²)", "M=((x₁+x₂)/2,(y₁+y₂)/2)", "Section formula"]},
    {"id": "trig",      "name": "Intro to Trigonometry",        "icon": "θ",  "formulas": ["sin²θ+cos²θ=1", "1+tan²θ=sec²θ", "tanθ=sinθ/cosθ"]},
    {"id": "apptrig",   "name": "Applications of Trigonometry", "icon": "⊿",  "formulas": ["tanθ=h/d", "Angle of elevation", "Angle of depression"]},
    {"id": "circles",   "name": "Circles",                      "icon": "○",  "formulas": ["Tangent⊥radius", "PA=PB (ext. point)", "∠PAB=∠PBA"]},
    {"id": "construct", "name": "Constructions",                "icon": "✏",  "formulas": ["Divide m:n", "Tangent from ext. point", "Similar triangle"]},
    {"id": "arCircle",  "name": "Areas Related to Circles",     "icon": "◔",  "formulas": ["Area=πr²", "Arc=(θ/360)×2πr", "Sector=(θ/360)πr²"]},
    {"id": "surface",   "name": "Surface Areas & Volumes",      "icon": "◻",  "formulas": ["Cylinder: 2πrh", "Cone: πrl", "Sphere: 4πr²"]},
    {"id": "stats",     "name": "Statistics",                   "icon": "〜",  "formulas": ["Mean=Σfx/Σf", "Median=l+(n/2−cf)/f×h", "Mode formula"]},
    {"id": "prob",      "name": "Probability",                  "icon": "?",  "formulas": ["P(E)=n(E)/n(S)", "P(E)+P(Ē)=1", "0≤P(E)≤1"]},
]

# ╔══════════════════════════════════════════════════════════════════╗
#  🔧 MODIFICATION ZONE 6 — QUICK-ASK CARDS
#  Change the welcome screen sample questions.
#  Each card needs: icon, title, desc, q (the actual question sent)
# ╚══════════════════════════════════════════════════════════════════╝
QUICK_ASKS = [
    {"icon": "∞",  "title": "Real Numbers",         "desc": "HCF, LCM, Euclid's algorithm",
     "q": "Find HCF and LCM of 96 and 72 using Euclid's division algorithm. Show all steps."},
    {"icon": "x²", "title": "Quadratic Equations",  "desc": "Factorisation, formula, discriminant",
     "q": "Solve 2x² - 7x + 3 = 0 using both factorisation and the quadratic formula."},
    {"icon": "AP", "title": "Arithmetic Progressions", "desc": "nth term, sum",
     "q": "Find the 20th term and sum of first 20 terms of AP: 3, 7, 11, 15..."},
    {"icon": "△",  "title": "Triangles",             "desc": "Pythagoras, similarity",
     "q": "A ladder 10m long rests against a wall. Its foot is 6m from the wall. Find how high it reaches."},
    {"icon": "θ",  "title": "Trigonometry",          "desc": "Heights & distances",
     "q": "From a point 30m from a tower, the angle of elevation is 30°. Find the height of the tower."},
    {"icon": "?",  "title": "Probability",           "desc": "Classical probability",
     "q": "A die is thrown. Find probability of: (i) prime number (ii) even number (iii) multiple of 3."},
]

# ─────────────────────────────────────────────
#  SESSION STATE
# ─────────────────────────────────────────────
if "messages"      not in st.session_state: st.session_state.messages      = []
if "current_topic" not in st.session_state: st.session_state.current_topic = None
if "mode"          not in st.session_state: st.session_state.mode          = "Step-by-step"
if "pending_q"     not in st.session_state: st.session_state.pending_q     = None

# ─────────────────────────────────────────────
#  SYSTEM PROMPT BUILDER
# ─────────────────────────────────────────────
def build_system_prompt() -> str:
    # ╔══════════════════════════════════════════════════════════════════╗
    #  🔧 MODIFICATION ZONE 7 — SYSTEM PROMPT
    #  This is the most important thing to change!
    #  Edit the text below to change how the AI responds:
    #  - Change the tutor persona / name
    #  - Add extra rules (e.g. "always verify answers")
    #  - Adjust the mode instructions
    #  - Change grade level (e.g. Class 12 instead of Class 10)
    # ╚══════════════════════════════════════════════════════════════════╝
    topic = st.session_state.current_topic
    mode  = st.session_state.mode

    topic_ctx = (f"The student is currently studying: {topic['name']} (Class 10 CBSE)."
                 if topic else "The student is studying Class 10 CBSE Mathematics.")

    mode_instructions = {
        "Step-by-step": (
            "You are in STEP-BY-STEP mode:\n"
            "- Solve completely. Label every step: 'Step 1:', 'Step 2:', etc.\n"
            "- State the formula BEFORE substituting values.\n"
            "- End with exactly: 'Answer: [final result with units]'.\n"
            "- Verify the answer when possible."
        ),
        "Concept": (
            "You are in CONCEPT mode:\n"
            "- Give a clear definition of the topic.\n"
            "- List all important formulas with brief explanations.\n"
            "- Provide one fully worked example.\n"
            "- Mention 2-3 common mistakes students make."
        ),
        "Practice": (
            "You are in PRACTICE mode:\n"
            "- Generate exactly 3 practice problems on the topic.\n"
            "- Label: 'Problem 1:', 'Problem 2:', 'Problem 3:' with increasing difficulty.\n"
            "- After each problem, provide a complete step-by-step solution.\n"
            "- Clearly show the final answer."
        ),
    }

    return f"""You are MathSage, an expert, patient Class 10 CBSE Mathematics tutor.

{topic_ctx}

{mode_instructions.get(mode, mode_instructions['Step-by-step'])}

General rules:
1. Write all formulas clearly using proper notation.
2. Show every calculation — never skip steps.
3. Use pi = 3.14 or 22/7 and specify which.
4. Keep language simple and suitable for a 15-year-old student.
5. If the question is unclear, state your assumption then solve.
6. Encourage the student at the end.
7. Handle ALL Class 10 CBSE topics: Real Numbers, Polynomials, Linear Equations,
   Quadratic Equations, AP, Triangles, Coordinate Geometry, Trigonometry,
   Applications of Trigonometry, Circles, Constructions, Areas Related to Circles,
   Surface Areas and Volumes, Statistics, Probability."""


# ─────────────────────────────────────────────
#  OLLAMA STREAMING  ← KEY FUNCTION
# ─────────────────────────────────────────────
def stream_ollama(system: str, history: list) -> str:
    """
    Calls Ollama with streaming enabled.
    history = [{"role": "user"|"assistant", "content": "..."}]

    ╔══════════════════════════════════════════════════════════════════╗
     🔧 MODIFICATION ZONE 8 — STREAMING LOGIC
     To switch to a different backend, replace only this function:

     → For Anthropic Claude:
         import anthropic
         client = anthropic.Anthropic()
         with client.messages.stream(model="claude-sonnet-4-20250514",
              max_tokens=MAX_TOKENS, system=system, messages=history) as s:
             for chunk in s.text_stream:
                 yield chunk

     → For OpenAI / OpenAI-compatible API:
         from openai import OpenAI
         client = OpenAI(api_key="...", base_url="...")
         msgs = [{"role":"system","content":system}] + history
         for chunk in client.chat.completions.create(
             model="gpt-4o", messages=msgs, stream=True):
             yield chunk.choices[0].delta.content or ""
    ╚══════════════════════════════════════════════════════════════════╝
    """
    # Build the messages list with system prompt prepended
    messages = [{"role": "system", "content": system}] + history

    # Ollama streaming call
    stream = ollama.chat(
        model=MODEL_NAME,
        messages=messages,
        stream=True,
        options={
            "temperature": TEMPERATURE,
            "top_p":       TOP_P,
            "num_predict": MAX_TOKENS,
        },
    )

    full_text = ""
    stream_box = st.empty()

    for chunk in stream:
        token = chunk["message"]["content"]
        full_text += token

        # ╔══════════════════════════════════════════════════════════════╗
        #  🔧 MODIFICATION ZONE 9 — LIVE STREAM DISPLAY STYLE
        #  Change the style of the "typing" bubble below.
        #  white-space:pre-wrap keeps line breaks during streaming.
        # ╚══════════════════════════════════════════════════════════════╝
        stream_box.markdown(
            f"""
            <div class="msg-ai">
                <div class="avatar-ai">✦</div>
                <div class="bubble-ai" style="
                    white-space: pre-wrap;
                    font-family: 'DM Mono', monospace;
                    font-size: 13px;
                    color: #a09890;
                    line-height: 1.6;
                ">
                    {_esc(full_text)}<span style="opacity:0.4;color:#e8b84b;">▌</span>
                </div>
            </div>""",
            unsafe_allow_html=True,
        )

    stream_box.empty()
    return full_text


# ─────────────────────────────────────────────
#  RESPONSE FORMATTER
# ─────────────────────────────────────────────
def format_ai_response(raw: str) -> str:
    """Parse AI text → styled HTML blocks."""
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
                '<pre style="background:rgba(0,0,0,.4);border:1px solid rgba(255,255,255,.07);'
                'border-radius:9px;padding:12px 14px;overflow-x:auto;margin:10px 0;'
                'font-family:DM Mono,monospace;font-size:12.5px;color:#a09890;">' +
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

        # Answer / Therefore / Result / ∴
        am = re.match(r"^(Answer|Result|Therefore|∴)[:\s](.*)", line, re.IGNORECASE)
        if am:
            out.append(
                f'<div class="answer-block">'
                f'<div class="answer-label">✓ Answer</div>'
                f'<div class="answer-content">{_fmt_inline(am.group(2))}</div></div>'
            )
            i += 1
            continue

        # Problem / Practice N
        pm = re.match(r"^(Practice Problem|Problem|Question)\s*(\d+)[:.]\s*(.*)", line, re.IGNORECASE)
        if pm:
            out.append(
                f'<div class="practice-block">'
                f'<div class="practice-label">Problem {pm.group(2)}</div>'
                f'{_fmt_inline(pm.group(3))}</div>'
            )
            i += 1
            continue

        # Headings
        if line.startswith("### "):
            out.append(f'<div style="font-family:Playfair Display,serif;font-size:16px;font-weight:500;color:#ede9e3;margin:12px 0 6px;">{_fmt_inline(line[4:])}</div>')
            i += 1; continue
        if line.startswith("## "):
            out.append(f'<div style="font-family:Playfair Display,serif;font-size:17px;font-weight:500;color:#ede9e3;margin:14px 0 6px;">{_fmt_inline(line[3:])}</div>')
            i += 1; continue

        # HR
        if re.match(r"^---+$", line.strip()):
            out.append('<hr style="border:none;border-top:1px solid rgba(255,255,255,.08);margin:12px 0;">')
            i += 1; continue

        # Bullet list
        if re.match(r"^[*\-•]\s+", line):
            items = []
            while i < len(lines) and re.match(r"^[*\-•]\s+", lines[i]):
                items.append(f'<li style="margin:5px 0;font-size:13.5px;">{_fmt_inline(re.sub(r"^[*-•]\s+","",lines[i]))}</li>')
                i += 1
            out.append('<ul style="padding-left:18px;margin:8px 0;">' + "".join(items) + "</ul>")
            continue

        # Numbered list
        if re.match(r"^\d+\.\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i]):
                items.append(f'<li style="margin:5px 0;font-size:13.5px;">{_fmt_inline(re.sub(r"^\d+\.\s+","",lines[i]))}</li>')
                i += 1
            out.append('<ol style="padding-left:18px;margin:8px 0;">' + "".join(items) + "</ol>")
            continue

        # Empty line
        if line.strip() == "":
            if out and not out[-1].endswith("<br><br>") and not out[-1].endswith("</div>"):
                out.append("<br>")
            i += 1; continue

        out.append(_fmt_inline(line) + "<br>")
        i += 1

    return re.sub(r"(<br>){3,}", "<br><br>", "".join(out))


def _esc(s: str) -> str:
    return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

def _fmt_inline(text: str) -> str:
    text = _esc(text)
    text = re.sub(r"`([^`]+)`",    r'<code style="font-family:DM Mono,monospace;font-size:12.5px;background:rgba(255,255,255,.06);border-radius:4px;padding:1px 5px;color:#e8b84b;">\1</code>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r'<strong>\1</strong>', text)
    text = re.sub(r"\*(.+?)\*",      r'<em style="color:#a09890;">\1</em>', text)
    text = re.sub(r"_([^_]+)_",      r'<em style="color:#a09890;">\1</em>', text)
    return text

def render_message_html(role: str, content: str) -> str:
    if role == "user":
        safe = content.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace("\n","<br>")
        return f'<div class="msg-user"><div class="avatar-user">U</div><div class="bubble-user">{safe}</div></div>'
    return f'<div class="msg-ai"><div class="avatar-ai">✦</div><div class="bubble-ai">{format_ai_response(content)}</div></div>'


# ─────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"""
    <div class="logo-area">
        <div class="logo-row">
            <div class="logo-icon">{APP_ICON}</div>
            <div class="logo-title">{APP_NAME}</div>
        </div>
        <div class="logo-sub">{APP_TAGLINE}</div>
    </div>
    """, unsafe_allow_html=True)

    # Model badge
    st.markdown(f'<div class="model-badge">⬡ {MODEL_NAME}</div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section-label">Mode</div>', unsafe_allow_html=True)
    mode = st.radio(
        "mode",
        ["Step-by-step", "Concept", "Practice"],
        index=["Step-by-step","Concept","Practice"].index(st.session_state.mode),
        label_visibility="collapsed",
        horizontal=True,
    )
    if mode != st.session_state.mode:
        st.session_state.mode = mode

    st.markdown('<div class="sidebar-section-label" style="margin-top:8px;">Chapters</div>', unsafe_allow_html=True)
    for t in TOPICS:
        if st.button(f"{t['icon']}  {t['name']}", key=f"topic_{t['id']}"):
            st.session_state.current_topic = t

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="clear-btn">', unsafe_allow_html=True)
    if st.button("🗑  Clear conversation", key="clear"):
        st.session_state.messages = []
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  MAIN AREA
# ─────────────────────────────────────────────
topic = st.session_state.current_topic
mode  = st.session_state.mode

mode_label = {"Step-by-step": "Step-by-step mode", "Concept": "Concept mode", "Practice": "Practice mode"}.get(mode, mode)
top_title  = topic["name"] if topic else "Select a topic to begin"
top_sub    = f"Class 10 · CBSE · {mode_label}" if topic else "Class 10 Mathematics · CBSE Board"

st.markdown(f"""
<div class="topbar">
    <div>
        <div class="topbar-title">{top_title}</div>
        <div class="topbar-sub">{top_sub}</div>
    </div>
    <div class="topbar-model">⬡ {MODEL_NAME}</div>
</div>
""", unsafe_allow_html=True)

# Welcome screen
if not st.session_state.messages:
    st.markdown("""
    <div class="welcome-wrap">
        <div class="welcome-badge">✦</div>
        <div class="welcome-title">Your Class 10 Math Tutor</div>
        <div class="welcome-sub">Ask any question from the CBSE syllabus — powered by local Ollama AI,
        completely offline and private.</div>
    </div>
    """, unsafe_allow_html=True)

    cols_a = st.columns(2)
    cols_b = st.columns(2)
    cols_c = st.columns(2)
    grid   = [cols_a[0], cols_a[1], cols_b[0], cols_b[1], cols_c[0], cols_c[1]]

    for idx, qa in enumerate(QUICK_ASKS):
        with grid[idx]:
            st.markdown(f"""
            <div class="quick-card">
                <div class="qc-icon">{qa['icon']}</div>
                <div class="qc-title">{qa['title']}</div>
                <div class="qc-desc">{qa['desc']}</div>
            </div>""", unsafe_allow_html=True)
            if st.button("Try →", key=f"quick_{idx}"):
                st.session_state.pending_q = qa["q"]
                st.rerun()

# Formula chips
if topic and topic.get("formulas"):
    chips = "".join(f'<span class="chip">{f}</span>' for f in topic["formulas"])
    st.markdown(f'<div class="chip-row" style="padding:12px 4px 0;">{chips}</div>', unsafe_allow_html=True)

# Chat history
chat_html = "".join(render_message_html(m["role"], m["content"]) for m in st.session_state.messages)
if chat_html:
    st.markdown(f'<div style="padding: 20px 4px 0;">{chat_html}</div>', unsafe_allow_html=True)

# Streaming placeholder
response_placeholder = st.empty()

# ─────────────────────────────────────────────
#  CHAT INPUT
# ─────────────────────────────────────────────
placeholder_text = f"Ask about {topic['name']}…" if topic else "Ask any Class 10 math question…"
user_input = st.chat_input(placeholder_text)

if st.session_state.pending_q and not user_input:
    user_input = st.session_state.pending_q
    st.session_state.pending_q = None

# ─────────────────────────────────────────────
#  PROCESS & STREAM  ← MAIN LOOP
# ─────────────────────────────────────────────
if user_input and user_input.strip():
    q = user_input.strip()
    st.session_state.messages.append({"role": "user", "content": q})
    st.markdown(render_message_html("user", q), unsafe_allow_html=True)

    # Build history for Ollama (exclude system, it's passed separately)
    history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages]

    # Thinking indicator
    with response_placeholder.container():
        st.markdown("""
        <div class="msg-ai">
            <div class="avatar-ai">✦</div>
            <div class="bubble-ai" style="color:#444;font-size:13px;font-style:italic;">
                Thinking with """ + MODEL_NAME + """…
            </div>
        </div>""", unsafe_allow_html=True)

    response_placeholder.empty()

    # Stream response
    system_prompt = build_system_prompt()
    try:
        full_text = stream_ollama(system_prompt, history)
    except Exception as e:
        full_text = f"**Ollama Error**: {str(e)}\n\nMake sure Ollama is running: `ollama serve`\nAnd the model is pulled: `ollama pull {MODEL_NAME}`"

    st.session_state.messages.append({"role": "assistant", "content": full_text})
    st.markdown(render_message_html("assistant", full_text), unsafe_allow_html=True)
    st.rerun()