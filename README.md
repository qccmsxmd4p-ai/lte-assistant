# 📡 LTE Assistant

An educational chatbot that explains **4G LTE** networks in French: architecture, interfaces, frequency bands, radio access techniques and key concepts. It ships with a modern **Streamlit web app** and a lightweight **Tkinter desktop app**, both powered by the same rule-based engine.

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Tests](https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white)](tests/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **Live demo:** _add your Streamlit Community Cloud link here_

<p align="center"><img src="assets/architecture.png" alt="LTE architecture diagram" width="760"></p>

## ✨ Features

- **Natural-language questions** in French, accent-insensitive ("Différence entre FDD et TDD", "Agrégation de porteuses"…).
- **Coverage of the LTE essentials**
  - Architecture: E-UTRAN, eNodeB, EPC, MME, SGW, PGW, HSS, PCRF
  - Interfaces: Uu, X2, S1-MME, S1-U, S5/S8, S11, Gx
  - Frequency bands: 1, 3, 7, 8, 20, 28, 38, 40 (FDD/TDD, Moroccan operators)
  - Access techniques: OFDMA, SC-FDMA, MIMO, Carrier Aggregation
  - Concepts: handover, QoS, scheduling, HARQ, performance figures
- **Comparisons**: OFDMA vs SC-FDMA, FDD vs TDD, low/mid/high bands.
- **Web UI**: chat, quick-topic sidebar, interactive architecture overview, frequency-band table, JSON export of the conversation.
- **Desktop UI** (Tkinter) for offline use, no extra dependency.
- **Tested**: pytest suite covering every quick topic plus regression tests.

## 🚀 Quick start

```bash
git clone https://github.com/Yusuf-Haf02/lte-assistant.git
cd lte-assistant
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

streamlit run app.py      # web interface
python desktop_app.py     # desktop interface (Tkinter)
```

## 🧠 How it works

```
question ─► normalize (lowercase, no accents)
         ─► detect intent  (regex patterns: architecture, interfaces, frequencies, …)
         ─► detect entity  (whole-word match on ids, names and aliases, e.g. "Agrégation de porteuses")
         ─► build answer   (comparison, specific element, or category overview)
```

The assistant is deliberately **rule-based**: answers come from a curated knowledge base, so they are deterministic, explainable and free of hallucinations. The trade-off is that it only knows what is in the knowledge base.

## 🗂️ Project structure

```
lte-assistant/
├── app.py                  Streamlit web interface
├── desktop_app.py          Tkinter desktop interface
├── lte_assistant/
│   ├── __init__.py
│   └── engine.py           Knowledge base + intent/entity detection + answers
├── tests/test_engine.py    pytest suite
├── assets/architecture.png
├── .streamlit/config.toml  Dark theme
├── requirements.txt
└── LICENSE
```

## 🧪 Run the tests

```bash
pip install -r requirements-dev.txt
pytest
```

## ☁️ Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. On [share.streamlit.io](https://share.streamlit.io) choose **New app**, select the repo, branch `main`, main file `app.py`.
3. Copy the generated URL into the **Live demo** line above.

## 🛠️ Extending the knowledge base

All content lives in `LTEAssistant.__init__` (`architecture_lte`, `interfaces_lte`, `bandes_frequences`, `techniques_acces`, `concepts_cles`, `performances`). Add an entry with a `nom` such as `"HARQ (Hybrid Automatic Repeat Request)"`: the identifier, the full name and any parenthesised alias are all recognised automatically. Add a test in `tests/test_engine.py`.

## 🗺️ Roadmap

- English language support
- 5G NR knowledge base (gNB, AMF, UPF, SA/NSA)
- Fuzzy matching and "did you mean…?" suggestions
- Quiz mode to test your LTE knowledge

## 👤 Author

**Youssef El Hafiane** — Telecom & Network Engineer, Rabat, Morocco
[LinkedIn](https://www.linkedin.com/in/youssef-el-hafiane-01a490291) · [GitHub](https://github.com/Yusuf-Haf02)

Released under the [MIT License](LICENSE).

<!-- Tip: add a screenshot of the app as assets/screenshot.png and put it under the title:
     <img src="assets/screenshot.png" alt="LTE Assistant web interface"> -->
