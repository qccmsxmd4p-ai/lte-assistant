"""LTE Assistant Pro — Advanced Streamlit web interface with intelligent responses.

Run with:  streamlit run app_advanced.py
"""

import html
import json
import streamlit as st

from lte_assistant.advanced_engine import AdvancedLTEAssistant
from lte_assistant.visualizations import (
    create_topic_distribution_chart,
    create_performance_chart,
    create_latency_comparison
)

st.set_page_config(
    page_title="LTE Assistant Pro",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------------------------------- #
# Content & Config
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
        "Interfaces du réseau cœur"
    ],
    "📶 Fréquences": [
        "Bandes LTE au Maroc",
        "Différence entre FDD et TDD",
        "Band 3 avec exemples"
    ],
    "🧪 Techniques": [
        "Compare OFDMA et SC-FDMA",
        "Comment fonctionne le MIMO en détail",
        "Agrégation de porteuses"
    ],
    "💡 Concepts": [
        "Processus de handover avec exemples",
        "QoS en LTE",
        "Scheduling des ressources"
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
.metric-card {background: linear-gradient(135deg, #12131f 0%, #1a1b2e 100%);
  border: 1px solid rgba(139,123,255,0.3); border-radius: 12px; padding: 16px;
  text-align: center;}
.metric-value {font-size: 2rem; font-weight: 800; color: #8b7bff;}
.metric-label {color: #8f8ea8; font-size: 0.85rem; margin-top: 4px;}
.info-box {background: rgba(139,123,255,0.1); border-left: 4px solid #8b7bff;
  padding: 12px; border-radius: 6px; margin: 10px 0;}
.success-box {background: rgba(123,255,182,0.1); border-left: 4px solid #7bffb6;
  padding: 12px; border-radius: 6px; margin: 10px 0;}
[data-testid="stSidebar"] .stButton button {width:100%; text-align:left; justify-content:flex-start;
  font-size:.84rem; border:1px solid rgba(255,255,255,.1); padding: 8px 12px;
  transition: all 0.2s ease;}
[data-testid="stSidebar"] .stButton button:hover {border-color:#22e0d6; color:#22e0d6;
  background: rgba(34,224,214,0.05);}
</style>
"""

# --------------------------------------------------------------------------- #
# Helper Functions
# --------------------------------------------------------------------------- #
def ask(question: str) -> None:
    answer = st.session_state.assistant.process_query(question)
    st.session_state.messages += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]

def reset() -> None:
    st.session_state.assistant = AdvancedLTEAssistant()
    st.session_state.messages = []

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
# Main Area
# --------------------------------------------------------------------------- #
prompt = st.chat_input("💬 Posez votre question sur le LTE (ex: « Explique le MME en détail avec des exemples »)")
if prompt:
    ask(prompt)

# Hero section
assistant = st.session_state.assistant
level_badge_colors = {
    "beginner": "#7bffb6",
    "intermediate": "#ffb648",
    "advanced": "#ff3d9a"
}

st.markdown(
    f'''<div class="hero">
        <h1>LTE Assistant Pro
            <span class="level-badge" style="background: rgba(139,123,255,0.15); color: {level_badge_colors[assistant.user_knowledge_level]}; border-color: {level_badge_colors[assistant.user_knowledge_level]};">
                {assistant.user_knowledge_level.upper()}
            </span>
        </h1>
        <p>Assistant pédagogique intelligent avec explications détaillées, exemples concrets et parcours d'apprentissage personnalisé</p>
        <span class="pill">IA Contextuelle</span>
        <span class="pill">Explications Avancées</span>
        <span class="pill">Exemples Réels</span>
        <span class="pill">Apprentissage Adaptatif</span>
    </div>''',
    unsafe_allow_html=True,
)

# Tabs
tab_chat, tab_analytics, tab_perf = st.tabs([
    "💬 Assistant Intelligent",
    "📈 Statistiques & Progression",
    "📊 Performances LTE"
])

with tab_chat:
    if not st.session_state.messages:
        st.markdown(
            """
            <div class='info-box'>
                <b>🎯 Modes d'interaction disponibles:</b><br><br>
                <b>1️⃣ Mode Basique</b>: Question simple → Réponse concise<br>
                <i>Exemple: "Qu'est-ce qu'un eNodeB?"</i><br><br>

                <b>2️⃣ Mode Détaillé</b>: Utilisez "détail", "explique", "approfondir"<br>
                <i>Exemple: "Explique en détail le fonctionnement du MME"</i><br><br>

                <b>3️⃣ Mode Exemples</b>: Demandez des cas pratiques<br>
                <i>Exemple: "Donne-moi des exemples concrets de handover"</i><br><br>

                <b>4️⃣ Mode Comparaison</b>: Comparez des technologies<br>
                <i>Exemple: "Compare OFDMA et SC-FDMA"</i>
            </div>
            """,
            unsafe_allow_html=True
        )

        cards_html = ""
        for i, t, d in CAPABILITIES:
            cards_html += f'<div class="cap"><div style="font-size: 2rem;">{i}</div><b>{t}</b><span>{d}</span></div>'

        st.markdown(
            f"<div class='cap-grid'>{cards_html}</div>",
            unsafe_allow_html=True,
        )

    # Display conversation
    for m in st.session_state.messages:
        with st.chat_message(m["role"], avatar="🧑‍🎓" if m["role"] == "user" else "🤖"):
            st.markdown(m["content"])

with tab_analytics:
    st.caption("Statistiques d'utilisation et progression dans l'apprentissage.")

    analytics = st.session_state.assistant.analytics
    assistant = st.session_state.assistant

    # Overall stats
    st.markdown("### 📊 Vue d'ensemble de la session")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-value'>{analytics.get_query_count()}</div>
            <div class='metric-label'>Questions posées</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        feedback_stats = analytics.get_feedback_stats()
        satisfaction = f"{feedback_stats['satisfaction_rate']:.0f}%" if feedback_stats['total'] > 0 else "N/A"
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-value'>{satisfaction}</div>
            <div class='metric-label'>Satisfaction</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-value'>{len(assistant.topics_covered)}</div>
            <div class='metric-label'>Sujets explorés</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        level_display = assistant.user_knowledge_level.upper()
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-value' style='font-size: 1.3rem;'>{level_display}</div>
            <div class='metric-label'>Niveau détecté</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Topic distribution
    col1, col2 = st.columns([2, 1])

    with col1:
        topic_stats = dict(analytics.topic_stats)
        if topic_stats:
            st.markdown("### 📊 Distribution des sujets")
            fig = create_topic_distribution_chart(topic_stats)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.markdown("""
            <div class='info-box'>
                <b>ℹ️ Aucune statistique disponible</b><br>
                Posez des questions pour voir la distribution des sujets consultés.
            </div>
            """, unsafe_allow_html=True)

    with col2:
        st.markdown("### 🎯 Sujets explorés")
        if assistant.topics_covered:
            for topic in list(assistant.topics_covered)[:10]:
                st.markdown(f"✅ {topic}")
        else:
            st.info("Commencez à poser des questions!")

    # Learning path suggestions
    if analytics.get_query_count() > 0:
        st.markdown("---")
        st.markdown("### 🎓 Parcours d'apprentissage suggéré")

        suggested_path = assistant.learning_paths.get(assistant.user_knowledge_level, [])

        if suggested_path:
            st.markdown(f"""
            <div class='success-box'>
                <b>Niveau {assistant.user_knowledge_level.upper()}</b><br>
                Voici les sujets recommandés pour progresser:
            </div>
            """, unsafe_allow_html=True)

            for i, topic in enumerate(suggested_path, 1):
                status = "✅" if topic in assistant.topics_covered else "⭕"
                st.markdown(f"{status} **{i}.** {topic.replace('_', ' ').title()}")

with tab_perf:
    st.caption("Visualisations des performances LTE.")

    col1, col2 = st.columns(2)

    with col1:
        st.plotly_chart(create_performance_chart(), use_container_width=True)

    with col2:
        st.plotly_chart(create_latency_comparison(), use_container_width=True)

    # Performance metrics
    st.markdown("### 📊 Métriques de performance LTE")

    perf_cols = st.columns(4)

    metrics_data = [
        ("Débit max (DL)", "1 Gbps", "⬇️", "LTE-A Cat 16"),
        ("Débit max (UL)", "100 Mbps", "⬆️", "LTE-A Cat 16"),
        ("Latence", "10-20 ms", "⚡", "Plan utilisateur"),
        ("Utilisateurs", "200-400", "👥", "Par cellule")
    ]

    for i, (label, value, emoji, help_text) in enumerate(metrics_data):
        with perf_cols[i]:
            st.markdown(f"""
            <div class='metric-card'>
                <div style='font-size: 2rem; margin-bottom: 8px;'>{emoji}</div>
                <div class='metric-value'>{value}</div>
                <div class='metric-label'>{label}</div>
                <div style='font-size: 0.7rem; color: #8f8ea8; margin-top: 6px;'>{help_text}</div>
            </div>
            """, unsafe_allow_html=True)
