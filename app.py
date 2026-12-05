"""LTE Assistant — Streamlit web interface.

Run with:  streamlit run app.py
"""

import html
import json

import streamlit as st

from lte_assistant import LTEAssistant

st.set_page_config(page_title="LTE Assistant", page_icon="📡", layout="wide")

# --------------------------------------------------------------------------- #
# Content
# --------------------------------------------------------------------------- #
TOPICS = {
    "🏗️ Architecture": ["Qu'est-ce qu'un eNodeB?", "Expliquer le rôle du MME", "Architecture générale LTE"],
    "🔌 Interfaces": ["Interface X2", "Interface S1", "Interfaces du réseau cœur"],
    "📶 Fréquences": ["Bandes LTE au Maroc", "Différence entre FDD et TDD", "Bandes de fréquences basses"],
    "🧪 Techniques d'accès": ["OFDMA vs SC-FDMA", "Comment fonctionne le MIMO", "Agrégation de porteuses"],
    "💡 Concepts": ["Processus de handover", "QoS en LTE", "Scheduling des ressources"],
}

CAPABILITIES = [
    ("🏗️", "Architecture", "eNodeB, MME, SGW, PGW, HSS, PCRF"),
    ("🔌", "Interfaces", "Uu, X2, S1, S5/S8, S11, Gx"),
    ("📶", "Fréquences", "Bandes LTE, FDD vs TDD, Maroc"),
    ("🧪", "Accès radio", "OFDMA, SC-FDMA, MIMO, CA"),
    ("💡", "Concepts", "Handover, QoS, scheduling, HARQ"),
]

CSS = """
<style>
#MainMenu, footer {visibility: hidden;}
.block-container {padding-top: 2rem; max-width: 1100px;}
.hero h1 {font-size: 2.3rem; margin: 0 0 .2rem 0;
  background: linear-gradient(100deg,#8b7bff,#ff3d9a); -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;}
.hero p {color:#8f8ea8; margin:0 0 1.2rem 0;}
.pill {display:inline-block; font-size:.72rem; padding:3px 10px; margin-right:6px;
  border-radius:100px; border:1px solid rgba(255,255,255,.12); color:#8f8ea8;}
.cap-grid {display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:12px; margin:14px 0 6px;}
.cap {background:#12131f; border:1px solid rgba(255,255,255,.08); border-radius:14px; padding:14px;}
.cap b {display:block; margin:4px 0 2px;} .cap span {color:#8f8ea8; font-size:.8rem;}
.ans {line-height:1.55; font-size:.95rem;}
.ans .t {font-weight:700; font-size:1.02rem; color:#22e0d6; margin-bottom:2px;}
.ans .h {font-weight:600; color:#8b7bff; margin-top:6px;}
.ans .li {padding-left:14px; text-indent:-12px; color:#e9e8f5;}
.ans .sp {height:6px;}
[data-testid="stSidebar"] .stButton button {width:100%; text-align:left; justify-content:flex-start;
  font-size:.82rem; border:1px solid rgba(255,255,255,.1);}
[data-testid="stSidebar"] .stButton button:hover {border-color:#22e0d6; color:#22e0d6;}
</style>
"""

ARCH_SVG = """
<svg viewBox="0 0 900 420" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI,Arial,sans-serif">
  <rect width="900" height="420" rx="16" fill="#0a0a12"/>
  <defs><style>
    .n{fill:#12131f;stroke:#8b7bff;stroke-width:1.6;rx:10} .r{fill:#12131f;stroke:#22e0d6;stroke-width:1.6;rx:10}
    .t{fill:#e9e8f5;font-size:15px;font-weight:700;text-anchor:middle} .s{fill:#8f8ea8;font-size:11px;text-anchor:middle}
    .l{stroke:#ffb648;stroke-width:1.8;fill:none} .lb{fill:#ffb648;font-size:12px;font-weight:600;text-anchor:middle}
  </style></defs>
  <rect x="372" y="28" width="400" height="364" rx="16" fill="none" stroke="#ff3d9a" stroke-dasharray="6 5"/>
  <text x="572" y="20" class="s" style="fill:#ff3d9a;font-weight:700;font-size:13px">EPC — Evolved Packet Core</text>
  <rect x="190" y="150" width="110" height="60" class="r"/><text x="245" y="178" class="t">eNodeB</text><text x="245" y="196" class="s">E-UTRAN</text>
  <rect x="190" y="300" width="110" height="60" class="r"/><text x="245" y="328" class="t">eNodeB</text><text x="245" y="346" class="s">E-UTRAN</text>
  <rect x="20" y="150" width="90" height="60" class="r"/><text x="65" y="186" class="t">UE</text>
  <rect x="400" y="60" width="110" height="52" class="n"/><text x="455" y="82" class="t">MME</text><text x="455" y="99" class="s">Mobilité</text>
  <rect x="630" y="60" width="110" height="52" class="n"/><text x="685" y="82" class="t">HSS</text><text x="685" y="99" class="s">Abonnés</text>
  <rect x="400" y="200" width="110" height="52" class="n"/><text x="455" y="222" class="t">SGW</text><text x="455" y="239" class="s">Serving GW</text>
  <rect x="630" y="200" width="110" height="52" class="n"/><text x="685" y="222" class="t">PGW</text><text x="685" y="239" class="s">PDN GW</text>
  <rect x="630" y="310" width="110" height="52" class="n"/><text x="685" y="332" class="t">PCRF</text><text x="685" y="349" class="s">Politiques / QoS</text>
  <rect x="800" y="200" width="90" height="52" class="r"/><text x="845" y="222" class="t">Internet</text><text x="845" y="239" class="s">PDN</text>
  <path class="l" d="M110 180 H190"/><text x="150" y="172" class="lb">Uu</text>
  <path class="l" d="M300 165 L400 88"/><text x="332" y="112" class="lb">S1-MME</text>
  <path class="l" d="M300 195 L400 224"/><text x="338" y="226" class="lb">S1-U</text>
  <path class="l" d="M245 210 V300" stroke-dasharray="5 4"/><text x="268" y="262" class="lb">X2</text>
  <path class="l" d="M455 112 V200"/><text x="478" y="160" class="lb">S11</text>
  <path class="l" d="M510 86 H630"/><text x="570" y="78" class="lb">S6a</text>
  <path class="l" d="M510 226 H630"/><text x="570" y="218" class="lb">S5/S8</text>
  <path class="l" d="M685 252 V310"/><text x="708" y="286" class="lb">Gx</text>
  <path class="l" d="M740 226 H800"/><text x="770" y="218" class="lb">SGi</text>
</svg>
"""


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def format_answer(text: str) -> str:
    """Turn the engine's plain-text answer into lightly styled HTML (safe: input is escaped)."""
    out = []
    for i, line in enumerate(text.split("\n")):
        esc = html.escape(line)
        s = esc.strip()
        if not s:
            out.append('<div class="sp"></div>')
        elif s.startswith("- "):
            out.append(f'<div class="li" style="margin-left:{(len(esc) - len(esc.lstrip())) * 6}px">• {s[2:]}</div>')
        elif i == 0:
            out.append(f'<div class="t">{esc}</div>')
        elif s.endswith(":"):
            out.append(f'<div class="h">{esc}</div>')
        else:
            out.append(f"<div>{esc}</div>")
    return f'<div class="ans">{"".join(out)}</div>'


def ask(question: str) -> None:
    answer = st.session_state.assistant.process_query(question)
    st.session_state.messages += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]


def reset() -> None:
    st.session_state.assistant = LTEAssistant()
    st.session_state.messages = []


if "assistant" not in st.session_state:
    reset()

st.markdown(CSS, unsafe_allow_html=True)

# --------------------------------------------------------------------------- #
# Sidebar
# --------------------------------------------------------------------------- #
with st.sidebar:
    st.markdown("### 📡 LTE Assistant")
    st.caption("Sujets rapides")
    for category, questions in TOPICS.items():
        st.markdown(f"**{category}**")
        for q in questions:
            st.button(q, key=f"topic-{q}", on_click=ask, args=(q,))
    st.divider()
    st.button("🗑️ Nouvelle conversation", on_click=reset)
    st.download_button(
        "💾 Exporter la conversation (JSON)",
        data=json.dumps(st.session_state.assistant.conversation_history, ensure_ascii=False, indent=2),
        file_name="conversation_lte.json",
        mime="application/json",
        disabled=not st.session_state.messages,
    )

# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
prompt = st.chat_input("Posez votre question sur le LTE (ex. « Qu'est-ce qu'un eNodeB ? »)")
if prompt:
    ask(prompt)

st.markdown(
    '<div class="hero"><h1>LTE Assistant</h1>'
    "<p>Assistant pédagogique pour comprendre le réseau 4G LTE : architecture, interfaces, fréquences, accès radio.</p>"
    '<span class="pill">Python</span><span class="pill">Streamlit</span>'
    '<span class="pill">NLP à base de règles</span><span class="pill">Français</span></div>',
    unsafe_allow_html=True,
)

tab_chat, tab_arch, tab_freq = st.tabs(["💬 Assistant", "🗺️ Architecture LTE", "📶 Bandes de fréquences"])

with tab_chat:
    if not st.session_state.messages:
        cards = "".join(f'<div class="cap"><div>{i}</div><b>{t}</b><span>{d}</span></div>' for i, t, d in CAPABILITIES)
        st.markdown(
            f"**Bienvenue !** Posez une question ou choisissez un sujet dans le menu de gauche.<div class='cap-grid'>{cards}</div>",
            unsafe_allow_html=True,
        )
    for m in st.session_state.messages:
        with st.chat_message(m["role"], avatar="🧑‍🎓" if m["role"] == "user" else "📡"):
            if m["role"] == "user":
                st.write(m["content"])
            else:
                st.markdown(format_answer(m["content"]), unsafe_allow_html=True)

with tab_arch:
    st.caption("Vue simplifiée de l'architecture LTE et de ses interfaces.")
    st.image(ARCH_SVG)
    engine = st.session_state.assistant
    for key, info in engine.architecture_lte.items():
        with st.expander(info["nom"]):
            st.write(info["description"])
            if info.get("fonctions"):
                st.markdown("**Fonctions**\n" + "\n".join(f"- {f}" for f in info["fonctions"]))
            if info.get("interfaces"):
                st.markdown("**Interfaces** : " + ", ".join(i.upper() for i in info["interfaces"]))

with tab_freq:
    st.caption("Principales bandes LTE de la base de connaissances.")
    rows = [
        {
            "Bande": b["numero"],
            "Fréquence": b["nom"],
            "Largeur": b["largeur"],
            "Duplex": b["duplex"],
            "Utilisation": b["utilisation"],
            "Opérateurs (Maroc)": ", ".join(b.get("operateurs_maroc", [])) or "—",
        }
        for b in st.session_state.assistant.bandes_frequences.values()
    ]
    st.dataframe(rows, hide_index=True)
