"""Secure, session-only learning lab for LTE procedures and planning.

All calculations are educational estimates. Inputs are constrained to known
choices or numeric ranges, and no user text is executed or persisted.
"""

from __future__ import annotations

import html
import math
import re
from dataclasses import dataclass
from typing import Dict, Iterable, List, Mapping, Sequence


def _clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(upper, float(value)))


def _safe_text(value: object, limit: int = 240) -> str:
    text = re.sub(r"[\x00-\x1f\x7f]", " ", str(value))
    return html.escape(text.strip()[:limit], quote=True)


@dataclass(frozen=True)
class ProcedureStep:
    node: str
    interface: str
    message: str
    explanation: str
    failure: str


class LTELab:
    """Educational tools that complement the rule-based LTE assistant."""

    BANDS: Mapping[int, Mapping[str, object]] = {
        1: {"name": "2100 MHz", "role": "Capacité urbaine", "coverage_km": 2.5},
        3: {"name": "1800 MHz", "role": "Équilibre couverture/capacité", "coverage_km": 4.0},
        7: {"name": "2600 MHz", "role": "Forte capacité, faible portée", "coverage_km": 1.8},
        8: {"name": "900 MHz", "role": "Bonne couverture", "coverage_km": 8.0},
        20: {"name": "800 MHz", "role": "Couverture étendue", "coverage_km": 12.0},
        28: {"name": "700 MHz", "role": "Couverture rurale", "coverage_km": 15.0},
    }
    MIMO_GAINS = {1: 1.0, 2: 1.7, 4: 2.8, 8: 4.2}
    ENVIRONMENTS = {
        "dense": {"label": "Urbain dense", "spectral_efficiency": 1.6, "coverage_factor": 0.55},
        "urban": {"label": "Urbain", "spectral_efficiency": 2.2, "coverage_factor": 0.75},
        "indoor": {"label": "Intérieur", "spectral_efficiency": 1.8, "coverage_factor": 0.35},
        "rural": {"label": "Rural", "spectral_efficiency": 1.3, "coverage_factor": 1.0},
    }
    SYMPTOMS = {
        "attach": "Échec d'attachement",
        "no-data": "Attaché mais pas de données",
        "handover": "Coupure pendant un déplacement",
        "slow": "Débit anormalement faible",
        "voice": "Échec d'appel VoLTE",
    }

    def procedures(self) -> Dict[str, List[ProcedureStep]]:
        return {
            "attach": [
                ProcedureStep("UE", "Uu", "RRC Connection Request", "Le terminal demande une connexion radio.", "Échec d'accès aléatoire ou cellule saturée."),
                ProcedureStep("eNodeB", "S1-MME", "Initial UE Message", "La demande NAS est relayée au MME.", "S1-MME ou SCTP indisponible."),
                ProcedureStep("MME", "S6a", "Authentication Information Request", "Le MME demande les vecteurs d'authentification au HSS.", "Profil ou IMSI inconnu dans le HSS."),
                ProcedureStep("UE", "NAS", "Authentication Response", "La SIM prouve son identité.", "Clé SIM et profil HSS incohérents."),
                ProcedureStep("MME", "S11", "Create Session Request", "Le MME demande la création des tunnels de données.", "Sélection SGW/PGW ou APN invalide."),
                ProcedureStep("PGW", "Gx", "Credit Control Request", "Les règles QoS et de facturation sont demandées.", "PCRF injoignable ou politique refusée."),
                ProcedureStep("UE", "Uu", "Attach Complete", "L'adresse IP est acceptée et la session est active.", "Configuration radio du bearer refusée."),
            ],
            "handover": [
                ProcedureStep("UE", "Uu", "Measurement Report", "Le terminal signale une cellule voisine meilleure.", "Mesures instables ou voisinage non configuré."),
                ProcedureStep("eNodeB source", "X2", "Handover Request", "La cellule cible réserve les ressources.", "Interface X2 absente ou cible saturée."),
                ProcedureStep("eNodeB source", "Uu", "RRC Reconfiguration", "Le terminal reçoit la cellule cible.", "Message perdu à la frontière radio."),
                ProcedureStep("UE", "Uu", "RRC Reconfiguration Complete", "Le terminal confirme son arrivée.", "Échec de synchronisation radio."),
                ProcedureStep("eNodeB cible", "S1-U", "Path Switch", "Le SGW redirige les données vers la nouvelle cellule.", "Temporisation du changement de chemin."),
            ],
            "paging": [
                ProcedureStep("Réseau", "SGi", "Paquet entrant", "Des données arrivent pour un terminal inactif.", "Aucune session ou adresse IP associée."),
                ProcedureStep("SGW", "S11", "Downlink Data Notification", "Le MME est informé qu'un réveil est nécessaire.", "Contexte MME perdu."),
                ProcedureStep("MME", "S1-MME", "Paging", "Les eNodeB de la Tracking Area diffusent l'appel.", "Tracking Area incorrecte."),
                ProcedureStep("UE", "Uu", "Service Request", "Le terminal revient à l'état connecté.", "Terminal éteint ou hors couverture."),
            ],
            "volte": [
                ProcedureStep("UE", "SIP/IMS", "SIP INVITE", "Le terminal demande l'établissement de l'appel.", "IMS APN ou enregistrement SIP absent."),
                ProcedureStep("PCRF", "Gx", "Règle QCI 1", "Un bearer à débit garanti est autorisé.", "Politique vocale absente."),
                ProcedureStep("eNodeB", "Uu", "Bearer voix dédié", "Les ressources radio prioritaires sont allouées.", "Ressources GBR insuffisantes."),
                ProcedureStep("UE", "RTP", "Flux audio", "La voix circule avec priorité élevée.", "Perte radio ou gigue excessive."),
            ],
            "bearer": [
                ProcedureStep("Application", "SGi", "Nouveau flux", "Un service nécessite une QoS particulière.", "Flux non reconnu."),
                ProcedureStep("PCRF", "Gx", "PCC Rule", "Le PGW reçoit QCI, priorité et débits.", "Règle incompatible avec l'abonnement."),
                ProcedureStep("MME", "S1-MME", "E-RAB Setup", "Le bearer est signalé à l'eNodeB.", "Capacité du terminal insuffisante."),
                ProcedureStep("eNodeB", "Uu", "RRC Reconfiguration", "Les ressources radio sont activées.", "Échec d'admission radio."),
            ],
        }

    def simulate(self, procedure: str, failed_step: int = 0) -> Dict[str, object]:
        steps = self.procedures().get(procedure)
        if steps is None:
            raise ValueError("Procédure inconnue.")
        failed_step = int(_clamp(failed_step, 0, len(steps)))
        rendered = []
        for index, step in enumerate(steps, start=1):
            rendered.append({
                "index": index,
                "node": step.node,
                "interface": step.interface,
                "message": step.message,
                "explanation": step.explanation,
                "failure": step.failure,
                "status": "failed" if index == failed_step else "completed" if failed_step == 0 or index < failed_step else "not-reached",
            })
        return {"procedure": procedure, "steps": rendered}

    def dimension(self, *, band: int, bandwidth_mhz: float, mimo: int, carriers: int,
                  users: int, environment: str) -> Dict[str, object]:
        if band not in self.BANDS:
            raise ValueError("Bande non prise en charge.")
        if environment not in self.ENVIRONMENTS:
            raise ValueError("Environnement inconnu.")
        bandwidth = _clamp(bandwidth_mhz, 1.4, 20)
        carriers = int(_clamp(carriers, 1, 5))
        users = int(_clamp(users, 1, 1000))
        mimo_gain = self.MIMO_GAINS.get(int(mimo), 1.0)
        profile = self.ENVIRONMENTS[environment]
        total_bandwidth = bandwidth * carriers
        usable_prbs = total_bandwidth * 5 * 0.85
        downlink = usable_prbs * 0.18 * float(profile["spectral_efficiency"]) * mimo_gain
        uplink = downlink * 0.35
        coverage = float(self.BANDS[band]["coverage_km"]) * float(profile["coverage_factor"])
        per_user = downlink / users
        return {
            "estimate": True,
            "band": self.BANDS[band]["name"],
            "role": self.BANDS[band]["role"],
            "environment": profile["label"],
            "total_bandwidth_mhz": round(total_bandwidth, 1),
            "usable_prbs": round(usable_prbs),
            "downlink_mbps": round(downlink, 1),
            "uplink_mbps": round(uplink, 1),
            "coverage_km": round(coverage, 1),
            "throughput_per_user_mbps": round(per_user, 2),
            "capacity_status": "Confortable" if per_user >= 5 else "Limité" if per_user >= 1 else "Saturé",
            "recommendation": self._capacity_recommendation(per_user, band, carriers),
        }

    def _capacity_recommendation(self, per_user: float, band: int, carriers: int) -> str:
        if per_user < 1:
            return "Ajouter une porteuse, réduire la zone ou décharger la cellule."
        if band in {20, 28} and carriers == 1:
            return "La couverture est bonne ; ajouter une bande haute pour la capacité."
        if band == 7:
            return "Bonne capacité locale ; compléter avec 800/1800 MHz pour la couverture."
        return "Configuration équilibrée pour un scénario pédagogique."

    def diagnose(self, symptom: str) -> List[Dict[str, str]]:
        if symptom not in self.SYMPTOMS:
            raise ValueError("Symptôme inconnu.")
        catalogs = {
            "attach": [
                ("Radio", "Vérifier couverture, accès aléatoire et rejet RRC."),
                ("MME/HSS", "Vérifier l'authentification, l'IMSI et l'abonnement."),
                ("APN", "Vérifier que l'APN demandé est autorisé."),
            ],
            "no-data": [
                ("Bearer par défaut", "Vérifier la création de session S11/S5."),
                ("PGW/PCRF", "Vérifier l'allocation IP et les règles Gx."),
                ("DNS", "Vérifier la résolution après obtention de l'adresse IP."),
            ],
            "handover": [
                ("Voisinage", "Vérifier les relations et fréquences des cellules voisines."),
                ("X2", "Vérifier la disponibilité de X2 ; sinon le handover passe par S1."),
                ("Cible", "Vérifier l'admission et la charge de la cellule cible."),
            ],
            "slow": [
                ("Radio", "Vérifier RSRP, SINR, modulation et MIMO réellement utilisés."),
                ("Charge", "Vérifier l'utilisation des PRB et le nombre d'utilisateurs actifs."),
                ("Politique", "Vérifier une limitation de débit appliquée par PCRF."),
            ],
            "voice": [
                ("IMS", "Vérifier l'APN IMS et l'enregistrement SIP."),
                ("QCI 1", "Vérifier la création du bearer voix à débit garanti."),
                ("Radio", "Vérifier la couverture et la continuité pendant l'appel."),
            ],
        }
        return [{"area": area, "check": check} for area, check in catalogs[symptom]]

    def quiz(self, topic: str) -> List[Dict[str, object]]:
        questions = {
            "architecture": [
                ("Quel élément gère l'authentification et la mobilité ?", ["eNodeB", "MME", "PGW"], 1),
                ("Quel chemin transporte les données utilisateur ?", ["UE-eNodeB-MME", "UE-eNodeB-SGW-PGW", "UE-HSS-PCRF"], 1),
            ],
            "interfaces": [
                ("Quelle interface relie deux eNodeB ?", ["S6a", "X2", "Gx"], 1),
                ("Quel protocole de contrôle utilise S6a ?", ["GTP-U", "Diameter", "RRC"], 1),
            ],
            "radio": [
                ("Quelle technique est utilisée en uplink LTE ?", ["OFDMA", "SC-FDMA", "CDMA"], 1),
                ("À quoi sert principalement le MIMO ?", ["Authentifier la SIM", "Améliorer débit et fiabilité", "Attribuer l'adresse IP"], 1),
            ],
            "qos": [
                ("Quel identificateur classe la QoS d'un bearer ?", ["IMSI", "QCI", "APN"], 1),
                ("Quel bearer convient à la voix prioritaire ?", ["Best effort", "QCI 1 GBR", "QCI 9 uniquement"], 1),
            ],
        }
        selected = questions.get(topic, questions["architecture"])
        return [{"question": q, "choices": choices, "answer": answer} for q, choices, answer in selected]

    def score_quiz(self, topic: str, answers: Sequence[int]) -> Dict[str, object]:
        quiz = self.quiz(topic)
        correct = sum(int(given) == int(item["answer"]) for given, item in zip(answers, quiz))
        score = round(100 * correct / len(quiz))
        return {
            "score": score,
            "correct": correct,
            "total": len(quiz),
            "level": "À revoir" if score < 50 else "En progression" if score < 100 else "Maîtrisé",
        }

    def fuzzy_suggestions(self, query: str, vocabulary: Iterable[str], limit: int = 3) -> List[str]:
        cleaned = re.sub(r"[^a-z0-9]+", " ", _safe_text(query).lower()).strip()
        if len(cleaned) < 3:
            return []
        try:
            from Levenshtein import distance
        except ImportError:
            distance = lambda left, right: _fallback_distance(left, right)
        scored = []
        for item in vocabulary:
            normalized = re.sub(r"[^a-z0-9]+", " ", item.lower())
            if cleaned in normalized:
                scored.append((0, item))
            else:
                scored.append((distance(cleaned[:80], normalized[:80]), item))
        scored.sort(key=lambda item: (item[0], item[1]))
        return [item for score, item in scored if score <= max(2, len(cleaned) // 4)][:limit]

    def protocol_stack(self) -> List[Dict[str, str]]:
        return [
            {"layer": "NAS", "scope": "UE ↔ MME", "role": "Mobilité, session et sécurité de bout en bout."},
            {"layer": "RRC", "scope": "UE ↔ eNodeB", "role": "Connexion radio, mesures, mobilité et bearers radio."},
            {"layer": "PDCP", "scope": "Uu", "role": "Chiffrement, intégrité et compression d'en-têtes."},
            {"layer": "RLC", "scope": "Uu", "role": "Segmentation et retransmission sélective."},
            {"layer": "MAC", "scope": "Uu", "role": "Scheduling, HARQ et multiplexage."},
            {"layer": "PHY", "scope": "Uu", "role": "OFDMA/SC-FDMA, modulation, MIMO et PRB."},
            {"layer": "S1AP/SCTP", "scope": "S1-MME", "role": "Signalisation fiable entre eNodeB et MME."},
            {"layer": "GTP", "scope": "S1-U/S5/S11", "role": "Tunnels de données ou signalisation du cœur."},
            {"layer": "Diameter", "scope": "S6a/Gx", "role": "Authentification HSS et politiques PCRF."},
        ]

    def morocco_scenarios(self) -> List[Dict[str, object]]:
        scenarios = [
            ("Couverture rurale", [20, 8, 3]),
            ("Ville équilibrée", [3, 1, 7]),
            ("Hotspot dense", [7, 3, 1]),
            ("Intérieur", [3, 7, 8]),
        ]
        result = []
        for name, bands in scenarios:
            result.append({
                "scenario": name,
                "mix": [f"Bande {band} · {self.BANDS[band]['name']}" for band in bands],
                "reason": "Couverture d'abord" if bands[0] in {8, 20, 28} else "Capacité complétée par une bande plus basse",
            })
        return result

    def kpi_series(self) -> Dict[str, List[float]]:
        hours = list(range(24))
        return {
            "Heure": [float(hour) for hour in hours],
            "RSRP (dBm)": [-92 + 8 * math.sin(hour / 3.5) for hour in hours],
            "SINR (dB)": [11 + 4 * math.cos(hour / 4) for hour in hours],
            "Débit cellule (Mbps)": [180 + 120 * math.sin((hour - 8) / 3.2) ** 2 for hour in hours],
            "Succès handover (%)": [98.2 - (2.5 if 7 <= hour <= 9 or 17 <= hour <= 19 else 0.4) for hour in hours],
            "PRB utilisés (%)": [35 + 55 * math.sin((hour - 8) / 3.2) ** 2 for hour in hours],
            "Latence (ms)": [18 + 9 * math.sin((hour - 8) / 3.2) ** 2 for hour in hours],
        }


def _fallback_distance(left: str, right: str) -> int:
    if abs(len(left) - len(right)) > 12:
        return 99
    previous = list(range(len(right) + 1))
    for i, left_char in enumerate(left, start=1):
        current = [i]
        for j, right_char in enumerate(right, start=1):
            current.append(min(
                current[-1] + 1,
                previous[j] + 1,
                previous[j - 1] + (left_char != right_char),
            ))
        previous = current
    return previous[-1]
