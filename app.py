"""LTE Assistant — Advanced Streamlit web interface.

Run with:  streamlit run app.py
"""

import html
import json
import streamlit as st

from lte_assistant.advanced_engine import AdvancedLTEAssistant
from lte_assistant.lab import LTELab
from lte_assistant.visualizations import (
    create_topic_distribution_chart,
    create_performance_chart,
    create_latency_comparison,
    create_kpi_chart,
)

st.set_page_config(
    page_title="LTE Assistant Pro",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------------------------------- #
# Content
# --------------------------------------------------------------------------- #
TOPICS = {
    "🏗️ Architecture": [
        "Qu'est-ce qu'un eNodeB?",
        "Explique en détail le rôle du MME",
        "Architecture générale LTE",
        "Comment fonctionne le SGW?",
        "Rôle du PCRF avec exemples"
    ],
    "🔌 Interfaces": [
        "Interface X2 en détail",
        "Interface S1",
        "Interfaces du réseau cœur",
        "Comment fonctionne Gx?"
    ],
    "📶 Fréquences": [
        "Bandes LTE au Maroc",
        "Différence entre FDD et TDD",
        "Bandes de fréquences basses",
        "Band 3 avec exemples"
    ],
    "🧪 Techniques d'accès": [
        "Compare OFDMA et SC-FDMA",
        "Comment fonctionne le MIMO en détail",
        "Agrégation de porteuses",
        "Modulations LTE"
    ],
    "💡 Concepts": [
        "Processus de handover avec exemples",
        "QoS en LTE",
        "Scheduling des ressources",
        "HARQ expliqué"
    ],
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
.block-container {padding-top: 2rem; max-width: 1200px;}
.hero h1 {font-size: 2.5rem; margin: 0 0 .3rem 0;
  background: linear-gradient(100deg,#8b7bff,#ff3d9a); -webkit-background-clip: text;
  -webkit-text-fill-color: transparent; font-weight: 800;}
.hero p {color:#8f8ea8; margin:0 0 1.2rem 0; font-size: 1.1rem;}
.hero .level-badge {display:inline-block; padding: 4px 12px; border-radius: 20px;
  font-size: 0.75rem; font-weight: 700; margin-left: 10px;
  background: rgba(139,123,255,0.2); color: #8b7bff; border: 1px solid #8b7bff;}
.pill {display:inline-block; font-size:.72rem; padding:3px 10px; margin-right:6px;
  border-radius:100px; border:1px solid rgba(255,255,255,.12); color:#8f8ea8;}
.cap-grid {display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:14px; margin:16px 0 10px;}
.cap {background:#12131f; border:1px solid rgba(255,255,255,.08); border-radius:14px; padding:16px;
  transition: all 0.3s ease;}
.cap:hover {border-color: #8b7bff; transform: translateY(-2px);}
.cap b {display:block; margin:6px 0 4px; font-size: 1.05rem;}
.cap span {color:#8f8ea8; font-size:.85rem; line-height: 1.4;}
.ans {line-height:1.65; font-size:.96rem; font-family: 'Segoe UI', system-ui, sans-serif;}
.ans .t {font-weight:700; font-size:1.1rem; color:#22e0d6; margin-bottom:4px;}
.ans .h {font-weight:600; color:#8b7bff; margin-top:8px; font-size: 1.02rem;}
.ans .li {padding-left:16px; text-indent:-14px; color:#e9e8f5; margin: 2px 0;}
.ans .sp {height:8px;}
.ans pre {background: #12131f; padding: 12px; border-radius: 8px; border-left: 3px solid #8b7bff;}
[data-testid="stSidebar"] .stButton button {width:100%; text-align:left; justify-content:flex-start;
  font-size:.84rem; border:1px solid rgba(255,255,255,.1); padding: 8px 12px;
  transition: all 0.2s ease;}
[data-testid="stSidebar"] .stButton button:hover {border-color:#22e0d6; color:#22e0d6;
  background: rgba(34,224,214,0.05);}
.metric-card {background: linear-gradient(135deg, #12131f 0%, #1a1b2e 100%);
  border: 1px solid rgba(139,123,255,0.3); border-radius: 12px; padding: 16px;
  text-align: center;}
.metric-value {font-size: 2rem; font-weight: 800; color: #8b7bff;}
.metric-label {color: #8f8ea8; font-size: 0.85rem; margin-top: 4px;}
.info-box {background: rgba(139,123,255,0.1); border-left: 4px solid #8b7bff;
  padding: 12px; border-radius: 6px; margin: 10px 0;}
.warning-box {background: rgba(255,184,72,0.1); border-left: 4px solid #ffb648;
  padding: 12px; border-radius: 6px; margin: 10px 0;}
.success-box {background: rgba(123,255,182,0.1); border-left: 4px solid #7bffb6;
  padding: 12px; border-radius: 6px; margin: 10px 0;}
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
    st.session_state.assistant = AdvancedLTEAssistant()
    st.session_state.lab = LTELab()
    st.session_state.messages = []


def record_feedback(query_index: int, is_positive: bool) -> None:
    """Store per-answer feedback only in the current Streamlit session."""
    st.session_state.assistant.analytics.log_feedback(query_index, is_positive)


def build_learning_report() -> str:
    """Build a self-contained HTML report from session-only learning data."""
    assistant = st.session_state.assistant
    analytics = assistant.analytics.export_analytics()
    progress = assistant.get_learning_progress()
    rows = "".join(
        f"<tr><td>{html.escape(str(item['query']))}</td>"
        f"<td>{html.escape(str(item['response_type']))}</td>"
        f"<td>{html.escape(str(item['timestamp']))}</td></tr>"
        for item in analytics["queries"]
    )
    topics = ", ".join(html.escape(str(topic)) for topic in progress["topics_covered"]) or "Aucun"
    return f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><title>Rapport LTE Assistant</title>
<style>body{{font-family:system-ui,sans-serif;max-width:960px;margin:40px auto;padding:0 20px;color:#182033}}
.card{{border:1px solid #dbe2ef;border-radius:12px;padding:16px;margin:16px 0}}
table{{border-collapse:collapse;width:100%}}th,td{{border-bottom:1px solid #dbe2ef;padding:8px;text-align:left}}
.badge{{display:inline-block;padding:4px 10px;border-radius:999px;background:#e7f0ff;color:#1454a6}}
</style></head><body><h1>📡 Rapport LTE Assistant</h1>
<div class="card"><h2>Progression</h2><p><span class="badge">{html.escape(str(progress['level']))}</span></p>
<p>Étapes complétées : {progress['completed_steps']}/{progress['total_steps']}</p>
<p>Sujets explorés : {topics}</p></div>
<div class="card"><h2>Session</h2><p>Questions : {analytics['total_queries']}</p>
<p>Feedback positif : {analytics['feedback_stats']['positive']} · négatif : {analytics['feedback_stats']['negative']}</p></div>
<div class="card"><h2>Historique des questions</h2>
<table><thead><tr><th>Question</th><th>Type</th><th>Date</th></tr></thead><tbody>{rows}</tbody></table></div>
<p><small>Rapport local généré depuis la session courante. Aucune donnée n'est envoyée à un service externe.</small></p>
</body></html>"""


if "assistant" not in st.session_state:
    reset()

st.markdown(CSS, unsafe_allow_html=True)

# --------------------------------------------------------------------------- #
# Sidebar
# --------------------------------------------------------------------------- #
with st.sidebar:
    st.markdown("### 📡 LTE Assistant Pro")

    # Display user level
    assistant = st.session_state.assistant
    level = assistant.user_knowledge_level
    level_colors = {
        "beginner": "#7bffb6",
        "intermediate": "#ffb648",
        "advanced": "#ff3d9a"
    }
    level_emoji = {
        "beginner": "🌱",
        "intermediate": "🔥",
        "advanced": "⚡"
    }

    st.markdown(f"""
    <div style='background: rgba(139,123,255,0.1); padding: 12px; border-radius: 8px; margin-bottom: 16px;'>
        <div style='font-size: 0.75rem; color: #8f8ea8; margin-bottom: 4px;'>NIVEAU DÉTECTÉ</div>
        <div style='font-size: 1.1rem; font-weight: 700; color: {level_colors[level]};'>
            {level_emoji[level]} {level.upper()}
        </div>
        <div style='font-size: 0.7rem; color: #8f8ea8; margin-top: 4px;'>
            {len(assistant.topics_covered)} sujets explorés
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.caption("🚀 Sujets rapides")
    for category, questions in TOPICS.items():
        with st.expander(f"{category}", expanded=False):
            for q in questions:
                st.button(q, key=f"topic-{q}", on_click=ask, args=(q,), use_container_width=True)

    st.divider()

    # Query modes
    st.caption("💡 Modes de réponse")
    st.markdown("""
    <div style='font-size: 0.75rem; line-height: 1.6; color: #8f8ea8;'>
        • <b>Basique</b>: "Qu'est-ce que..."<br>
        • <b>Détaillé</b>: "Explique en détail..."<br>
        • <b>Exemples</b>: "Donne des exemples de..."<br>
        • <b>Comparaison</b>: "Compare X et Y"
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        st.button("🗑️ Reset", on_click=reset, use_container_width=True)
    with col2:
        st.download_button(
            "💾 Export",
            data=json.dumps(assistant.conversation_history, ensure_ascii=False, indent=2),
            file_name="conversation_lte_advanced.json",
            mime="application/json",
            disabled=not st.session_state.messages,
            use_container_width=True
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

tab_chat, tab_arch, tab_freq, tab_perf, tab_analytics, tab_lab, tab_learning = st.tabs([
    "💬 Assistant",
    "🗺️ Architecture LTE",
    "📶 Bandes de fréquences",
    "📊 Performances LTE",
    "📈 Statistiques",
    "🧪 Laboratoire réseau",
    "🎓 Parcours avancé",
])

with tab_chat:
    if not st.session_state.messages:
        cards = "".join(f'<div class="cap"><div>{i}</div><b>{t}</b><span>{d}</span></div>' for i, t, d in CAPABILITIES)
        st.markdown(
            f"**Bienvenue !** Posez une question ou choisissez un sujet dans le menu de gauche.<div class='cap-grid'>{cards}</div>",
            unsafe_allow_html=True,
        )
    for message_index, m in enumerate(st.session_state.messages):
        with st.chat_message(m["role"], avatar="🧑‍🎓" if m["role"] == "user" else "📡"):
            if m["role"] == "user":
                st.write(m["content"])
            else:
                # The advanced engine emits Markdown with headings, lists, and code-like terms.
                st.markdown(m["content"])
                query_index = message_index // 2
                feedback = st.session_state.assistant.analytics.feedback.get(query_index)
                if feedback is None:
                    left, right = st.columns([1, 1])
                    left.button("👍 Utile", key=f"feedback-up-{message_index}", on_click=record_feedback, args=(query_index, True))
                    right.button("👎 À améliorer", key=f"feedback-down-{message_index}", on_click=record_feedback, args=(query_index, False))
                else:
                    st.caption("Merci pour votre retour.")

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

with tab_perf:
    st.caption("Visualisations des performances et comparaisons LTE.")

    col1, col2 = st.columns(2)

    with col1:
        st.plotly_chart(
            create_performance_chart(),
            use_container_width=True,
            config={"displaylogo": False, "responsive": True},
        )

    with col2:
        st.plotly_chart(
            create_latency_comparison(),
            use_container_width=True,
            config={"displaylogo": False, "responsive": True},
        )

    # Performance metrics display
    st.subheader("📊 Métriques de performance LTE")

    perf_cols = st.columns(4)

    with perf_cols[0]:
        st.metric("Débit max (DL)", "1 Gbps", help="Cat 16 LTE-Advanced")

    with perf_cols[1]:
        st.metric("Débit max (UL)", "100 Mbps", help="Cat 16 LTE-Advanced")

    with perf_cols[2]:
        st.metric("Latence (Plan U)", "10-20 ms", help="Latence du plan utilisateur")

    with perf_cols[3]:
        st.metric("Utilisateurs actifs", "200-400", help="Par cellule")

with tab_analytics:
    st.caption("Statistiques d'utilisation de votre session.")

    analytics = st.session_state.assistant.analytics
    progress = st.session_state.assistant.get_learning_progress()

    # Overall stats
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Questions posées", analytics.get_query_count())

    with col2:
        feedback_stats = analytics.get_feedback_stats()
        st.metric(
            "Taux de satisfaction",
            f"{feedback_stats['satisfaction_rate']:.0f}%" if feedback_stats['total'] > 0 else "N/A",
            help=f"Basé sur {feedback_stats['total']} retours"
        )

    with col3:
        duration = analytics.export_analytics()["session_duration"]
        st.metric("Durée de session", duration)

    st.progress(
        progress["completed_steps"] / progress["total_steps"]
        if progress["total_steps"]
        else 0,
        text=(
            f"Parcours {progress['level']} : "
            f"{progress['completed_steps']}/{progress['total_steps']} étapes"
        ),
    )

    st.divider()

    # Topic distribution chart
    topic_stats = dict(analytics.topic_stats)
    if topic_stats:
        st.subheader("📊 Distribution des sujets consultés")
        fig = create_topic_distribution_chart(topic_stats)
        if fig:
            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displaylogo": False, "responsive": True},
            )
    else:
        st.info("Posez des questions pour voir les statistiques de distribution des sujets.")

    # Recent queries
    if analytics.get_query_count() > 0:
        st.subheader("🕒 Questions récentes")
        recent = analytics.get_recent_queries(limit=10)
        for i, q in enumerate(reversed(recent), 1):
            st.text(f"{len(recent) - i + 1}. {q}")

    # Export analytics
    st.divider()
    st.download_button(
        "💾 Exporter les analytics (JSON)",
        data=json.dumps(
            {
                **analytics.export_analytics(),
                "learning_progress": progress,
            },
            ensure_ascii=False,
            indent=2,
        ),
        file_name="lte_assistant_analytics.json",
        mime="application/json",
        disabled=analytics.get_query_count() == 0,
    )

with tab_lab:
    st.caption("Simulations pédagogiques, calculs et diagnostic — toutes les données restent dans cette session.")
    lab = st.session_state.lab

    st.subheader("🔄 Simulateur de procédures")
    procedure_labels = {
        "attach": "Attach / connexion réseau",
        "handover": "Handover inter-cellule",
        "paging": "Paging / réveil du terminal",
        "volte": "Appel VoLTE",
        "bearer": "Création d'un bearer QoS",
    }
    procedure = st.selectbox("Procédure", list(procedure_labels), format_func=procedure_labels.get)
    procedure_data = lab.simulate(procedure)
    step_options = ["Aucune panne"] + [
        f"Étape {step['index']} — {step['node']} · {step['message']}"
        for step in procedure_data["steps"]
    ]
    failed_label = st.selectbox("Point de panne simulé", step_options)
    failed_step = step_options.index(failed_label) if failed_label != "Aucune panne" else 0
    simulation = lab.simulate(procedure, failed_step)

    for step in simulation["steps"]:
        status_icon = {"completed": "✅", "failed": "🛑", "not-reached": "⚪"}[step["status"]]
        with st.expander(f"{status_icon} {step['index']}. {step['node']} · {step['interface']} · {step['message']}", expanded=step["status"] == "failed"):
            st.write(step["explanation"])
            if step["status"] == "failed":
                st.warning(f"Point de contrôle : {step['failure']}")

    st.subheader("📐 Dimensionnement indicatif")
    d1, d2, d3 = st.columns(3)
    with d1:
        band = st.selectbox("Bande", sorted(lab.BANDS), format_func=lambda item: f"Band {item} · {lab.BANDS[item]['name']}")
        bandwidth = st.slider("Largeur d'une porteuse (MHz)", 1.4, 20.0, 20.0, 0.1)
    with d2:
        mimo = st.selectbox("MIMO", [1, 2, 4, 8], index=1, format_func=lambda item: f"{item}x{item}")
        carriers = st.slider("Nombre de porteuses", 1, 5, 1)
    with d3:
        users = st.number_input("Utilisateurs actifs", 1, 1000, 100, 1)
        environment = st.selectbox("Environnement", list(lab.ENVIRONMENTS), format_func=lambda item: lab.ENVIRONMENTS[item]["label"])
    estimate = lab.dimension(band=band, bandwidth_mhz=bandwidth, mimo=mimo, carriers=carriers, users=users, environment=environment)
    st.info("⚠️ Estimation pédagogique : les résultats réels dépendent du scheduler, du canal radio, de la modulation, du backhaul et de la configuration opérateur.")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Débit DL estimé", f"{estimate['downlink_mbps']} Mbps")
    m2.metric("Débit UL estimé", f"{estimate['uplink_mbps']} Mbps")
    m3.metric("Par utilisateur", f"{estimate['throughput_per_user_mbps']} Mbps")
    m4.metric("Portée indicative", f"{estimate['coverage_km']} km")
    st.success(f"Capacité : {estimate['capacity_status']} · {estimate['recommendation']}")

    st.subheader("🩺 Diagnostic guidé")
    symptom = st.selectbox("Symptôme", list(lab.SYMPTOMS), format_func=lab.SYMPTOMS.get)
    for item in lab.diagnose(symptom):
        st.markdown(f"**{item['area']}** — {item['check']}")

with tab_learning:
    st.caption("Apprentissage adaptatif, protocoles et scénarios de déploiement.")
    lab = st.session_state.lab
    st.subheader("🧱 Explorateur de protocoles")
    st.dataframe(lab.protocol_stack(), hide_index=True, use_container_width=True)

    st.subheader("🇲🇦 Scénarios de bandes au Maroc")
    st.dataframe(lab.morocco_scenarios(), hide_index=True, use_container_width=True)

    st.subheader("📡 KPI radio — données de démonstration")
    st.caption("Ces séries sont simulées pour l'apprentissage et ne représentent pas une mesure opérateur réelle.")
    kpi = lab.kpi_series()
    kpi_metric = st.selectbox("KPI", ["RSRP (dBm)", "SINR (dB)", "Débit cellule (Mbps)", "Succès handover (%)", "PRB utilisés (%)", "Latence (ms)"])
    kpi_colors = {
        "RSRP (dBm)": "#338ced",
        "SINR (dB)": "#00a888",
        "Débit cellule (Mbps)": "#e76624",
        "Succès handover (%)": "#0aac23",
        "PRB utilisés (%)": "#d28e05",
        "Latence (ms)": "#e24d8b",
    }
    st.plotly_chart(create_kpi_chart(kpi, kpi_metric, kpi_colors[kpi_metric]), use_container_width=True, config={"displaylogo": False, "responsive": True})

    st.subheader("🧠 Quiz adaptatif")
    quiz_topic = st.selectbox("Thème du quiz", ["architecture", "interfaces", "radio", "qos"], key="quiz-topic")
    quiz = lab.quiz(quiz_topic)
    quiz_answers = []
    for index, question in enumerate(quiz):
        choice = st.radio(question["question"], question["choices"], key=f"quiz-{quiz_topic}-{index}")
        quiz_answers.append(question["choices"].index(choice))
    if st.button("Évaluer mes réponses", type="primary"):
        result = lab.score_quiz(quiz_topic, quiz_answers)
        st.success(f"Score : {result['score']}% — {result['level']} ({result['correct']}/{result['total']})")

    st.subheader("🔎 Correction de questions")
    suggestion_query = st.text_input("Terme à retrouver", placeholder="ex. enodeb, mme, ofdma")
    vocabulary = list(st.session_state.assistant.architecture_lte) + list(st.session_state.assistant.interfaces_lte) + list(st.session_state.assistant.techniques_acces) + list(st.session_state.assistant.concepts_cles)
    if suggestion_query:
        suggestions = lab.fuzzy_suggestions(suggestion_query, vocabulary)
        st.write("Suggestions : " + (", ".join(f"`{item}`" for item in suggestions) if suggestions else "aucune correspondance proche"))

    st.subheader("📄 Rapport de progression")
    st.download_button(
        "Télécharger le rapport HTML",
        data=build_learning_report(),
        file_name="rapport_lte_assistant.html",
        mime="text/html",
        use_container_width=True,
    )
