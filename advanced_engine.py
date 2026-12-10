"""Advanced, context-aware facade over the complete LTE knowledge engine.

The advanced assistant intentionally reuses :class:`LTEAssistant` instead of
maintaining a second, partial knowledge base. This keeps every existing LTE
answer, comparison, frequency band, interface, and analytics event available
while adding adaptive explanations and learning guidance.
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from typing import Dict, List

from lte_assistant.engine import LTEAssistant


class AdvancedLTEAssistant(LTEAssistant):
    """LTE assistant with adaptive detail, context, and learning automation."""

    _ADVANCED_TERMS = {
        "scheduling",
        "icic",
        "harq",
        "son",
        "carrier aggregation",
        "agrégation de porteuses",
        "network slicing",
    }
    _INTERMEDIATE_TERMS = {
        "handover",
        "qos",
        "mimo",
        "ofdma",
        "sc-fdma",
        "bearer",
    }

    def __init__(self) -> None:
        super().__init__()
        self.conversation_context: List[str] = []
        self.user_knowledge_level = "beginner"
        self.topics_covered = set()
        self.learning_paths = {
            "beginner": [
                "Architecture générale",
                "eNodeB",
                "EPC",
                "Interfaces principales",
                "Bandes de fréquences",
            ],
            "intermediate": [
                "MME",
                "SGW et PGW",
                "OFDMA et SC-FDMA",
                "MIMO",
                "Handover",
                "QoS",
            ],
            "advanced": [
                "Carrier Aggregation",
                "ICIC et eICIC",
                "HARQ",
                "Scheduling",
                "SON",
                "Network Slicing",
            ],
        }

    def assess_knowledge_level(self, history: List[str]) -> str:
        """Infer a coarse learning level from recent questions."""
        normalized = [self.normalize_text(item) for item in history]
        advanced = sum(
            any(term in question for term in self._ADVANCED_TERMS)
            for question in normalized
        )
        intermediate = sum(
            any(term in question for term in self._INTERMEDIATE_TERMS)
            for question in normalized
        )
        if advanced >= 2:
            return "advanced"
        if intermediate >= 2:
            return "intermediate"
        return "beginner"

    def _wants_detail(self, query: str, entities: Dict) -> bool:
        normalized = self.normalize_text(query)
        detail_words = (
            "detail",
            "approfond",
            "complet",
            "fonctionne",
            "etapes",
            "technique",
        )
        return entities.get("definition", False) or any(
            word in normalized for word in detail_words
        )

    def _wants_examples(self, query: str) -> bool:
        normalized = self.normalize_text(query)
        return bool(
            re.search(
                r"\b(exemple|exemples|cas pratique|cas concret|concretement|situation reelle)\b",
                normalized,
            )
        )

    def _related_topics(self, entity_type: str, entity_id: str) -> List[str]:
        relationships = {
            "architecture": {
                "eutran": ["eNodeB", "Interface Uu", "Handover"],
                "enodeb": ["Interfaces X2 et S1", "OFDMA/MIMO", "Handover"],
                "epc": ["MME", "SGW/PGW", "QoS et PCRF"],
                "mme": ["HSS et EPS-AKA", "Tracking Area", "Paging"],
                "sgw": ["Tunnel GTP-U", "Handover", "PGW"],
                "pgw": ["APN", "PCRF/Gx", "Bearers et QoS"],
                "hss": ["Authentification", "Roaming", "Interface S6a"],
                "pcrf": ["QCI", "Policy and Charging Control", "Interface Gx"],
            },
            "interfaces": {
                "uu": ["PHY/MAC/RLC/PDCP/RRC", "OFDMA", "MIMO"],
                "x2": ["Handover", "eNodeB voisin", "Coordination inter-cellulaire"],
                "s1": ["S1-MME", "S1-U", "MME et SGW"],
            },
            "frequences": {
                "band_3": ["FDD", "Couverture/capacité", "Bandes 800 et 2600 MHz"],
            },
        }
        return relationships.get(entity_type, {}).get(entity_id, [])

    def _append_guidance(
        self, response: str, entity: Dict, query: str, entities: Dict
    ) -> str:
        """Add detailed explanations and useful next actions to a base answer."""
        entity_type = entity["type"]
        entity_id = entity["id"]
        related = self._related_topics(entity_type, entity_id)
        wants_detail = self._wants_detail(query, entities)
        wants_examples = self._wants_examples(query)

        deep_explanations = {
            "enodeb": (
                "L'eNodeB combine la station radio et les fonctions de contrôle de la cellule. "
                "Il mesure la qualité du lien, planifie les PRB, chiffre les données et prépare "
                "les handovers. Le chemin utilisateur est **UE → eNodeB → SGW → PGW**, tandis "
                "que la signalisation passe par **UE → eNodeB → MME**."
            ),
            "mme": (
                "Le MME appartient au plan de contrôle : il authentifie l'abonné avec le HSS, "
                "sélectionne les passerelles, gère les Tracking Areas et coordonne le paging et "
                "les handovers. Il ne transporte pas le trafic utilisateur ; ce rôle revient au "
                "chemin S1-U/SGW/PGW."
            ),
            "epc": (
                "L'EPC sépare le plan de contrôle (MME/HSS) du plan utilisateur (SGW/PGW). "
                "Cette séparation permet de gérer la mobilité et l'authentification sans mélanger "
                "la signalisation avec le transport des paquets IP. Le PCRF ajoute les politiques "
                "de QoS et de facturation."
            ),
            "pgw": (
                "Le PGW est la frontière entre l'EPC et le réseau de données externe. Il attribue "
                "l'adresse IP selon l'APN, applique les règles PCC reçues via Gx et distingue les "
                "bearers GBR des bearers non-GBR."
            ),
        }

        extra: List[str] = []
        if wants_detail:
            explanation = deep_explanations.get(entity_id)
            extra.append(
                "### 🔬 Explication approfondie\n"
                + (explanation or (
                    "Analysez les interfaces de l'élément, son rôle dans le plan de contrôle "
                    "ou le plan utilisateur, puis son interaction avec l'eNodeB et l'EPC."
                ))
            )
        if wants_examples:
            knowledge_bases = {
                "architecture": self.architecture_lte,
                "interfaces": self.interfaces_lte,
                "frequences": self.bandes_frequences,
                "techniques_acces": self.techniques_acces,
                "concepts": self.concepts_cles,
            }
            info = knowledge_bases.get(entity_type, {}).get(entity_id, {})
            examples = info.get("exemples_concrets", [])
            if not examples:
                examples = {
                    "mme": [
                        "Au démarrage du téléphone, le MME demande au HSS les données d'authentification de la SIM.",
                        "Lors d'un appel entrant, le MME déclenche un paging dans la Tracking Area du terminal.",
                        "Pendant un déplacement, il coordonne la signalisation d'un handover entre eNodeBs.",
                    ],
                    "x2": [
                        "Un terminal en voiture mesure la cellule voisine et l'eNodeB prépare le transfert via X2.",
                        "Le trafic passe de l'ancienne cellule à la nouvelle sans refaire toute l'authentification.",
                    ],
                }.get(entity_id, [])
            if examples:
                extra.append("### 💡 Cas concrets\n" + "\n".join(f"- {item}" for item in examples[:3]))
        if related:
            extra.append(
                "### 🔗 Pour continuer\n"
                + " · ".join(f"`{topic}`" for topic in related)
            )

        return response.rstrip() + ("\n\n" + "\n\n".join(extra) if extra else "")

    def process_query(self, query: str) -> str:
        """Process a query using the original engine plus adaptive guidance."""
        if not isinstance(query, str) or not query.strip():
            return "Veuillez saisir une question sur le LTE."

        self.conversation_context.append(query.strip())
        self.conversation_context = self.conversation_context[-50:]
        self.user_knowledge_level = self.assess_knowledge_level(self.conversation_context)

        entities = self.extract_entities(query)
        response = super().process_query(query)

        entity = entities.get("element_specifique")
        if entity:
            self.topics_covered.add(entity["id"])
            response = self._append_guidance(response, entity, query, entities)
        elif self.user_knowledge_level != "beginner":
            response += (
                "\n\n### 🎓 Parcours personnalisé\n"
                f"Niveau détecté : **{self.user_knowledge_level}**. "
                "Demandez `explique en détail`, `donne un exemple` ou `compare` "
                "pour activer le mode correspondant."
            )

        # Keep the stored assistant message identical to what the UI displays.
        if self.conversation_history and self.conversation_history[-1].get("bot") is not None:
            self.conversation_history[-1]["bot"] = response
        return response

    def get_learning_progress(self) -> Dict[str, object]:
        """Return serializable progress data for the analytics panel."""
        path = self.learning_paths[self.user_knowledge_level]
        completed = sum(
            1 for topic in path if self.normalize_text(topic) in {
                self.normalize_text(item) for item in self.topics_covered
            }
        )
        return {
            "level": self.user_knowledge_level,
            "topics_covered": sorted(self.topics_covered),
            "recommended_path": path,
            "completed_steps": completed,
            "total_steps": len(path),
        }

    def save_conversation(self, filename: str = "conversation_lte_advanced.json") -> str:
        """Save conversation, analytics, and learning progress as JSON."""
        payload = {
            "conversation": self.conversation_history,
            "analytics": self.analytics.export_analytics(),
            "learning_progress": self.get_learning_progress(),
            "saved_at": datetime.now().isoformat(),
        }
        with open(filename, "w", encoding="utf-8") as output:
            json.dump(payload, output, ensure_ascii=False, indent=2)
        return f"✅ Conversation sauvegardée dans {filename}"
