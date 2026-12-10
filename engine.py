"""Rule-based LTE (4G) learning assistant: knowledge base, intent detection and answers (French)."""

import re
import json
from datetime import datetime
from lte_assistant.analytics import Analytics


class LTEAssistant:
    def __init__(self):
        # Initialize analytics
        self.analytics = Analytics()
        # Base de connaissances sur l'architecture LTE
        self.architecture_lte = {
            "eutran": {
                "nom": "E-UTRAN (Evolved Universal Terrestrial Radio Access Network)",
                "description": "Partie d'accès radio du réseau LTE, composée principalement d'eNodeBs.",
                "composants": ["enodeb"],
                "interfaces": ["uu", "x2", "s1"]
            },
            "enodeb": {
                "nom": "eNodeB (Evolved Node B)",
                "description": "Station de base dans le réseau LTE qui gère la communication radio avec les terminaux mobiles.",
                "fonctions": [
                    "Gestion des ressources radio",
                    "Compression des en-têtes IP",
                    "Chiffrement",
                    "Connexion au réseau cœur via l'interface S1",
                    "Handover avec d'autres eNodeBs via l'interface X2"
                ],
                "interfaces": ["uu", "x2", "s1"]
            },
            "epc": {
                "nom": "EPC (Evolved Packet Core)",
                "description": "Réseau cœur du système LTE, entièrement basé sur IP.",
                "composants": ["mme", "sgw", "pgw", "hss", "pcrf"],
                "interfaces": ["s1", "s3", "s4", "s5", "s6", "s8", "s10", "s11", "gx"]
            },
            "mme": {
                "nom": "MME (Mobility Management Entity)",
                "description": "Entité de gestion de la mobilité, responsable de la signalisation entre le terminal et le réseau cœur.",
                "fonctions": [
                    "Authentification des utilisateurs",
                    "Gestion de la mobilité",
                    "Sélection du SGW",
                    "Handover entre eNodeBs"
                ],
                "interfaces": ["s1-mme", "s3", "s10", "s11"]
            },
            "sgw": {
                "nom": "SGW (Serving Gateway)",
                "description": "Passerelle de service qui achemine les paquets de données entre l'eNodeB et le PGW.",
                "fonctions": [
                    "Routage et transfert des paquets",
                    "Point d'ancrage de mobilité pour les handovers",
                    "Collecte des données de facturation"
                ],
                "interfaces": ["s1-u", "s4", "s5", "s8", "s11"]
            },
            "pgw": {
                "nom": "PGW (PDN Gateway)",
                "description": "Passerelle vers les réseaux de données externes (PDN - Packet Data Network).",
                "fonctions": [
                    "Allocation d'adresses IP aux terminaux",
                    "Filtrage des paquets",
                    "Application des politiques de QoS",
                    "Collecte des données de facturation"
                ],
                "interfaces": ["s5", "s8", "gx", "sgi"]
            },
            "hss": {
                "nom": "HSS (Home Subscriber Server)",
                "description": "Base de données contenant les informations des abonnés.",
                "fonctions": [
                    "Stockage des profils d'abonnés",
                    "Génération des données d'authentification",
                    "Support pour la mobilité entre réseaux"
                ],
                "interfaces": ["s6a"]
            },
            "pcrf": {
                "nom": "PCRF (Policy and Charging Rules Function)",
                "description": "Fonction de règles de politique et de facturation.",
                "fonctions": [
                    "Définition des politiques de QoS",
                    "Contrôle de facturation",
                    "Contrôle des services"
                ],
                "interfaces": ["gx", "rx"]
            }
        }
        
        # Base de connaissances sur les interfaces LTE
        self.interfaces_lte = {
            "uu": {
                "nom": "Uu",
                "description": "Interface radio entre le terminal utilisateur (UE) et l'eNodeB.",
                "protocoles": ["RRC", "PDCP", "RLC", "MAC", "PHY"],
                "fonctions": ["Transmission des données utilisateur", "Signalisation de contrôle"]
            },
            "x2": {
                "nom": "X2",
                "description": "Interface entre deux eNodeBs, utilisée principalement pour le handover.",
                "protocoles": ["X2AP", "GTP-U"],
                "fonctions": ["Handover", "Gestion de la charge", "Coordination d'interférences"]
            },
            "s1": {
                "nom": "S1",
                "description": "Interface entre l'eNodeB et le réseau cœur (EPC).",
                "variantes": ["s1-mme", "s1-u"],
                "protocoles": ["S1AP", "GTP-U", "SCTP"],
                "fonctions": ["Transfert des données utilisateur", "Signalisation de contrôle"]
            },
            "s1-mme": {
                "nom": "S1-MME",
                "description": "Interface de contrôle entre l'eNodeB et le MME.",
                "protocoles": ["S1AP", "SCTP"],
                "fonctions": ["Signalisation de contrôle"]
            },
            "s1-u": {
                "nom": "S1-U",
                "description": "Interface utilisateur entre l'eNodeB et le SGW.",
                "protocoles": ["GTP-U"],
                "fonctions": ["Transfert des données utilisateur"]
            },
            "s5": {
                "nom": "S5",
                "description": "Interface entre le SGW et le PGW dans le même réseau.",
                "protocoles": ["GTP-C", "GTP-U"],
                "fonctions": ["Transfert des données utilisateur", "Signalisation de contrôle"]
            },
            "s8": {
                "nom": "S8",
                "description": "Interface entre le SGW et le PGW dans des réseaux différents (roaming).",
                "protocoles": ["GTP-C", "GTP-U"],
                "fonctions": ["Transfert des données utilisateur", "Signalisation de contrôle"]
            },
            "s11": {
                "nom": "S11",
                "description": "Interface entre le MME et le SGW.",
                "protocoles": ["GTP-C"],
                "fonctions": ["Signalisation de contrôle"]
            },
            "gx": {
                "nom": "Gx",
                "description": "Interface entre le PCRF et le PGW.",
                "protocoles": ["Diameter"],
                "fonctions": ["Application des politiques de QoS", "Contrôle de facturation"]
            }
        }
        
        # Base de connaissances sur les bandes de fréquences LTE
        self.bandes_frequences = {
            "bande_1": {
                "numero": 1,
                "nom": "2100 MHz",
                "uplink": "1920-1980 MHz",
                "downlink": "2110-2170 MHz",
                "largeur": "60 MHz",
                "duplex": "FDD",
                "utilisation": "Europe, Asie, Afrique",
                "operateurs_maroc": ["Maroc Telecom", "Orange Maroc", "Inwi"]
            },
            "bande_3": {
                "numero": 3,
                "nom": "1800 MHz",
                "uplink": "1710-1785 MHz",
                "downlink": "1805-1880 MHz",
                "largeur": "75 MHz",
                "duplex": "FDD",
                "utilisation": "Europe, Asie, Afrique, Océanie",
                "operateurs_maroc": ["Maroc Telecom", "Orange Maroc", "Inwi"]
            },
            "bande_7": {
                "numero": 7,
                "nom": "2600 MHz",
                "uplink": "2500-2570 MHz",
                "downlink": "2620-2690 MHz",
                "largeur": "70 MHz",
                "duplex": "FDD",
                "utilisation": "Europe, Asie, Afrique",
                "operateurs_maroc": ["Maroc Telecom", "Orange Maroc", "Inwi"]
            },
            "bande_8": {
                "numero": 8,
                "nom": "900 MHz",
                "uplink": "880-915 MHz",
                "downlink": "925-960 MHz",
                "largeur": "35 MHz",
                "duplex": "FDD",
                "utilisation": "Europe, Asie, Afrique, Océanie",
                "operateurs_maroc": ["Maroc Telecom", "Orange Maroc", "Inwi"]
            },
            "bande_20": {
                "numero": 20,
                "nom": "800 MHz",
                "uplink": "832-862 MHz",
                "downlink": "791-821 MHz",
                "largeur": "30 MHz",
                "duplex": "FDD",
                "utilisation": "Europe, Moyen-Orient, Afrique",
                "operateurs_maroc": ["Maroc Telecom", "Orange Maroc", "Inwi"]
            },
            "bande_28": {
                "numero": 28,
                "nom": "700 MHz",
                "uplink": "703-748 MHz",
                "downlink": "758-803 MHz",
                "largeur": "45 MHz",
                "duplex": "FDD",
                "utilisation": "Asie-Pacifique, Amérique latine, Europe",
                "operateurs_maroc": []
            },
            "bande_38": {
                "numero": 38,
                "nom": "2600 MHz TDD",
                "uplink_downlink": "2570-2620 MHz",
                "largeur": "50 MHz",
                "duplex": "TDD",
                "utilisation": "Europe, Asie",
                "operateurs_maroc": []
            },
            "bande_40": {
                "numero": 40,
                "nom": "2300 MHz",
                "uplink_downlink": "2300-2400 MHz",
                "largeur": "100 MHz",
                "duplex": "TDD",
                "utilisation": "Asie, Afrique",
                "operateurs_maroc": []
            }
        }
        
        # Base de connaissances sur les techniques d'accès LTE
        self.techniques_acces = {
            "ofdma": {
                "nom": "OFDMA (Orthogonal Frequency Division Multiple Access)",
                "description": "Technique d'accès multiple utilisée en downlink (eNodeB vers UE) dans le LTE.",
                "avantages": [
                    "Résistance aux interférences multi-trajets",
                    "Flexibilité dans l'allocation des ressources",
                    "Efficacité spectrale élevée",
                    "Support de différentes largeurs de bande"
                ],
                "parametres": {
                    "espacement_sous_porteuses": "15 kHz",
                    "prefixe_cyclique": "Normal (4.7µs) ou Étendu (16.7µs)",
                    "symboles_par_slot": "7 (CP normal) ou 6 (CP étendu)"
                },
                "direction": "Downlink"
            },
            "sc-fdma": {
                "nom": "SC-FDMA (Single Carrier Frequency Division Multiple Access)",
                "description": "Technique d'accès multiple utilisée en uplink (UE vers eNodeB) dans le LTE.",
                "avantages": [
                    "Faible rapport puissance crête/puissance moyenne (PAPR)",
                    "Consommation d'énergie réduite pour les terminaux",
                    "Bonne efficacité d'amplification",
                    "Portée légèrement supérieure à l'OFDMA"
                ],
                "parametres": {
                    "espacement_sous_porteuses": "15 kHz",
                    "prefixe_cyclique": "Normal (4.7µs) ou Étendu (16.7µs)",
                    "symboles_par_slot": "7 (CP normal) ou 6 (CP étendu)"
                },
                "direction": "Uplink"
            },
            "mimo": {
                "nom": "MIMO (Multiple Input Multiple Output)",
                "description": "Technique utilisant plusieurs antennes à l'émission et à la réception pour améliorer les performances.",
                "types": [
                    "SU-MIMO (Single User MIMO)",
                    "MU-MIMO (Multi User MIMO)",
                    "Beamforming"
                ],
                "configurations": [
                    "2x2 MIMO (2 antennes d'émission, 2 antennes de réception)",
                    "4x4 MIMO (4 antennes d'émission, 4 antennes de réception)",
                    "8x8 MIMO (8 antennes d'émission, 8 antennes de réception)"
                ],
                "avantages": [
                    "Augmentation du débit",
                    "Amélioration de la fiabilité",
                    "Meilleure couverture",
                    "Efficacité spectrale accrue"
                ]
            },
            "carrier_aggregation": {
                "nom": "Carrier Aggregation (Agrégation de porteuses)",
                "description": "Technique permettant de combiner plusieurs bandes de fréquences pour augmenter la bande passante.",
                "categories": [
                    "Intra-band contiguous (bandes adjacentes dans la même bande)",
                    "Intra-band non-contiguous (bandes non adjacentes dans la même bande)",
                    "Inter-band (bandes dans des bandes de fréquences différentes)"
                ],
                "classes": [
                    "Classe A: 2 composantes",
                    "Classe B: 3 composantes",
                    "Classe C: 4 composantes",
                    "Classe D: 5 composantes"
                ],
                "avantages": [
                    "Augmentation du débit",
                    "Meilleure utilisation du spectre",
                    "Flexibilité dans la gestion des ressources"
                ]
            }
        }
        
        # Concepts clés du LTE
        self.concepts_cles = {
            "handover": {
                "nom": "Handover",
                "description": "Processus de transfert d'une connexion d'un eNodeB à un autre pendant que l'utilisateur se déplace.",
                "types": [
                    "Handover X2 (entre eNodeBs via l'interface X2)",
                    "Handover S1 (entre eNodeBs via le réseau cœur)",
                    "Handover intra-fréquence (même fréquence)",
                    "Handover inter-fréquence (fréquences différentes)"
                ],
                "etapes": [
                    "Mesures et rapports",
                    "Décision de handover",
                    "Préparation de handover",
                    "Exécution de handover",
                    "Finalisation de handover"
                ]
            },
            "qos": {
                "nom": "QoS (Quality of Service)",
                "description": "Mécanismes permettant de garantir différents niveaux de service pour différents types de trafic.",
                "parametres": [
                    "QCI (QoS Class Identifier)",
                    "ARP (Allocation and Retention Priority)",
                    "GBR (Guaranteed Bit Rate)",
                    "MBR (Maximum Bit Rate)"
                ],
                "classes": [
                    "QCI 1: Conversation vocale",
                    "QCI 2: Vidéoconférence",
                    "QCI 3: Jeux en temps réel",
                    "QCI 4: Vidéo en streaming",
                    "QCI 5: Signalisation IMS",
                    "QCI 6-9: Services non-GBR (best effort)"
                ]
            },
            "scheduling": {
                "nom": "Scheduling (Ordonnancement)",
                "description": "Processus d'allocation des ressources radio aux utilisateurs.",
                "algorithmes": [
                    "Round Robin",
                    "Proportional Fair",
                    "Maximum Throughput",
                    "QoS-aware"
                ],
                "unites": [
                    "PRB (Physical Resource Block)",
                    "TTI (Transmission Time Interval)"
                ],
                "facteurs": [
                    "Conditions du canal",
                    "Exigences de QoS",
                    "Historique d'allocation",
                    "Type de trafic"
                ]
            },
            "harq": {
                "nom": "HARQ (Hybrid Automatic Repeat Request)",
                "description": "Mécanisme combinant la correction d'erreurs (FEC) et la retransmission (ARQ).",
                "types": [
                    "Chase Combining",
                    "Incremental Redundancy"
                ],
                "avantages": [
                    "Amélioration de la fiabilité",
                    "Utilisation efficace des ressources",
                    "Adaptation aux conditions du canal"
                ]
            }
        }
        
        # Performances et capacités du LTE
        self.performances = {
            "debits": {
                "downlink": {
                    "cat_1": "10 Mbps",
                    "cat_3": "100 Mbps",
                    "cat_4": "150 Mbps",
                    "cat_6": "300 Mbps (avec CA)",
                    "cat_9": "450 Mbps (avec CA)",
                    "cat_16": "1 Gbps (avec CA et 4x4 MIMO)"
                },
                "uplink": {
                    "cat_1": "5 Mbps",
                    "cat_3": "50 Mbps",
                    "cat_4": "50 Mbps",
                    "cat_6": "50 Mbps",
                    "cat_9": "50 Mbps",
                    "cat_16": "100 Mbps"
                }
            },
            "latence": {
                "plan_utilisateur": "10-20 ms",
                "plan_controle": "50-100 ms (établissement de connexion)"
            },
            "capacite": {
                "utilisateurs_actifs": "200-400 par cellule",
                "utilisateurs_connectes": "Jusqu'à 1000 par cellule"
            },
            "mobilite": {
                "vitesse_supportee": "Jusqu'à 350 km/h (optimisé pour 0-15 km/h)"
            }
        }
        
        # Patterns pour la reconnaissance des questions
        self.patterns = {
            "architecture": r"\b(architecture|structure|composants?|éléments?|enodeb|mme|sgw|pgw|hss|pcrf|epc|eutran)\b",
            "interfaces": r"\b(interfaces?|uu|x2|s1|s5|s8|s11|gx|connexions?)\b",
            "frequences": r"\b(fréquences?|bandes?|spectrum|mhz|ghz|band|bande\s+\d+)\b",
            "techniques_acces": r"\b(techniques?\s+d'accès|ofdma|sc-fdma|mimo|carrier\s+aggregation|agrégation\s+de\s+porteuses)\b",
            "concepts": r"\b(handover|qos|scheduling|ordonnancement|harq)\b",
            "performances": r"\b(performances?|débits?|latence|capacité|vitesse|throughput)\b",
            "comparaison": r"\b(compare[rz]?|différences?|avantages?|inconvénients?|vs|versus)\b",
            "definition": r"\b(qu['e]est[\s-]ce\s+que|définition|signifie|explique[rz]?|c['e]est\s+quoi)\b"
        }
        
        # Les requêtes sont normalisées (sans accents) : les motifs doivent l'être aussi
        self.patterns = {k: self.normalize_text(v) for k, v in self.patterns.items()}

        # Historique des conversations
        self.conversation_history = []
    
    def normalize_text(self, text):
        """Normalise le texte en minuscules et sans accents"""
        text = text.lower()
        accents = {
            'é': 'e', 'è': 'e', 'ê': 'e', 'ë': 'e',
            'à': 'a', 'â': 'a', 'ä': 'a',
            'î': 'i', 'ï': 'i',
            'ô': 'o', 'ö': 'o',
            'ù': 'u', 'û': 'u', 'ü': 'u',
            'ÿ': 'y', 'ç': 'c'
        }
        for accent, sans_accent in accents.items():
            text = text.replace(accent, sans_accent)
        return text
    
    def _contains(self, text, term):
        """True si `term` apparaît comme mot entier dans `text` (les deux normalisés)."""
        term = self.normalize_text(term)
        return re.search(r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])", text) is not None

    def _matches(self, text, key, nom):
        """Un élément est reconnu par son identifiant, son nom complet ou ses alias entre parenthèses."""
        terms = {key.replace("_", " "), nom}
        before = nom.split("(")[0].strip()
        terms.add(before)
        terms.update(re.findall(r"\(([^)]+)\)", nom))
        return any(self._contains(text, t) for t in terms if len(t) > 1)

    def extract_entities(self, text):
        """Extrait les entités importantes du texte"""
        text = self.normalize_text(text)
        entities = {
            "architecture": False,
            "interfaces": False,
            "frequences": False,
            "techniques_acces": False,
            "concepts": False,
            "performances": False,
            "comparaison": False,
            "definition": False,
            "element_specifique": None
        }
        
        # Détection des catégories générales
        for category, pattern in self.patterns.items():
            if re.search(pattern, text):
                entities[category] = True
        
        # Recherche d'éléments spécifiques
        # Architecture
        for element in self.architecture_lte.keys():
            if self._matches(text, element, self.architecture_lte[element]["nom"]):
                entities["element_specifique"] = {"type": "architecture", "id": element}
                break
        
        # Interfaces
        if not entities["element_specifique"]:
            for interface in self.interfaces_lte.keys():
                if self._matches(text, interface, self.interfaces_lte[interface]["nom"]):
                    entities["element_specifique"] = {"type": "interfaces", "id": interface}
                    break
        
        # Bandes de fréquences
        if not entities["element_specifique"]:
            for bande in self.bandes_frequences.keys():
                if self._matches(text, bande, self.bandes_frequences[bande]["nom"]) or self._contains(text, f"bande {self.bandes_frequences[bande]['numero']}"):
                    entities["element_specifique"] = {"type": "frequences", "id": bande}
                    break
        
        # Techniques d'accès
        if not entities["element_specifique"]:
            for technique in self.techniques_acces.keys():
                if self._matches(text, technique, self.techniques_acces[technique]["nom"]):
                    entities["element_specifique"] = {"type": "techniques_acces", "id": technique}
                    break
        
        # Concepts clés
        if not entities["element_specifique"]:
            for concept in self.concepts_cles.keys():
                if self._matches(text, concept, self.concepts_cles[concept]["nom"]):
                    entities["element_specifique"] = {"type": "concepts", "id": concept}
                    break
        
        return entities
    
    def get_architecture_info(self, element=None):
        """Obtient les informations sur l'architecture LTE"""
        if element and element in self.architecture_lte:
            info = self.architecture_lte[element]
            response = f"{info['nom']}\n\n"
            response += f"Description: {info['description']}\n\n"
            
            if "fonctions" in info:
                response += "Fonctions principales:\n"
                for fonction in info["fonctions"]:
                    response += f"- {fonction}\n"
                response += "\n"
            
            if "composants" in info:
                response += "Composants:\n"
                for composant in info["composants"]:
                    if composant in self.architecture_lte:
                        response += f"- {self.architecture_lte[composant]['nom']}\n"
                response += "\n"
            
            if "interfaces" in info:
                response += "Interfaces:\n"
                for interface in info["interfaces"]:
                    if interface in self.interfaces_lte:
                        response += f"- {self.interfaces_lte[interface]['nom']}: {self.interfaces_lte[interface]['description']}\n"
            
            return response
        
        # Information générale sur l'architecture
        response = "Architecture du réseau LTE:\n\n"
        response += "Le réseau LTE est divisé en deux parties principales:\n\n"
        
        response += "1. E-UTRAN (Evolved Universal Terrestrial Radio Access Network):\n"
        response += "   - Composé d'eNodeBs (stations de base)\n"
        response += "   - Gère l'interface radio avec les terminaux\n"
        response += "   - Responsable de la gestion des ressources radio\n\n"
        
        response += "2. EPC (Evolved Packet Core):\n"
        response += "   - MME (Mobility Management Entity): Gestion de la mobilité et signalisation\n"
        response += "   - SGW (Serving Gateway): Routage des paquets de données\n"
        response += "   - PGW (PDN Gateway): Connexion aux réseaux externes\n"
        response += "   - HSS (Home Subscriber Server): Base de données des abonnés\n"
        response += "   - PCRF (Policy and Charging Rules Function): Gestion des politiques et facturation\n\n"
        
        response += "Pour plus de détails sur un élément spécifique, posez une question comme:\n"
        response += "\"Qu'est-ce qu'un eNodeB?\" ou \"Expliquez le rôle du MME\""
        
        return response
    
    def get_interface_info(self, interface=None):
        """Obtient les informations sur les interfaces LTE"""
        if interface and interface in self.interfaces_lte:
            info = self.interfaces_lte[interface]
            response = f"Interface {info['nom']}\n\n"
            response += f"Description: {info['description']}\n\n"
            
            if "protocoles" in info:
                response += "Protocoles utilisés:\n"
                for protocole in info["protocoles"]:
                    response += f"- {protocole}\n"
                response += "\n"
            
            if "fonctions" in info:
                response += "Fonctions principales:\n"
                for fonction in info["fonctions"]:
                    response += f"- {fonction}\n"
                response += "\n"
            
            if "variantes" in info:
                response += "Variantes:\n"
                for variante in info["variantes"]:
                    if variante in self.interfaces_lte:
                        response += f"- {self.interfaces_lte[variante]['nom']}: {self.interfaces_lte[variante]['description']}\n"
            
            return response
        
        # Information générale sur les interfaces
        response = "Interfaces principales du réseau LTE:\n\n"
        
        response += "1. Interface Uu:\n"
        response += "   - Interface radio entre le terminal (UE) et l'eNodeB\n"
        response += "   - Utilise OFDMA en downlink et SC-FDMA en uplink\n\n"
        
        response += "2. Interface X2:\n"
        response += "   - Connecte les eNodeBs entre eux\n"
        response += "   - Utilisée pour le handover et la coordination d'interférences\n\n"
        
        response += "3. Interface S1:\n"
        response += "   - Connecte l'eNodeB au réseau cœur (EPC)\n"
        response += "   - Divisée en S1-MME (signalisation) et S1-U (données utilisateur)\n\n"
        
        response += "4. Interfaces du réseau cœur:\n"
        response += "   - S5/S8: Entre SGW et PGW\n"
        response += "   - S11: Entre MME et SGW\n"
        response += "   - S6a: Entre MME et HSS\n"
        response += "   - Gx: Entre PCRF et PGW\n\n"
        
        response += "Pour plus de détails sur une interface spécifique, posez une question comme:\n"
        response += "\"Qu'est-ce que l'interface X2?\" ou \"Expliquez l'interface S1\""
        
        return response
    
    def get_frequence_info(self, bande=None):
        """Obtient les informations sur les bandes de fréquences LTE"""
        if bande and bande in self.bandes_frequences:
            info = self.bandes_frequences[bande]
            response = f"Bande {info['numero']} ({info['nom']})\n\n"
            
            if info['duplex'] == "FDD":
                response += f"Uplink: {info['uplink']}\n"
                response += f"Downlink: {info['downlink']}\n"
            else:  # TDD
                response += f"Uplink/Downlink: {info['uplink_downlink']}\n"
            
            response += f"Largeur de bande: {info['largeur']}\n"
            response += f"Mode duplex: {info['duplex']}\n"
            response += f"Utilisation principale: {info['utilisation']}\n\n"
            
            if info['operateurs_maroc']:
                response += "Opérateurs utilisant cette bande au Maroc:\n"
                for operateur in info['operateurs_maroc']:
                    response += f"- {operateur}\n"
            else:
                response += "Cette bande n'est pas utilisée au Maroc actuellement."
            
            return response
        
        # Information générale sur les bandes de fréquences
        response = "Bandes de fréquences LTE principales:\n\n"
        
        response += "Bandes FDD (Frequency Division Duplex):\n"
        response += "- Bande 1 (2100 MHz): Utilisée en Europe, Asie, Afrique\n"
        response += "- Bande 3 (1800 MHz): Très répandue mondialement\n"
        response += "- Bande 7 (2600 MHz): Haute capacité, utilisée en zones urbaines\n"
        response += "- Bande 8 (900 MHz): Bonne couverture, utilisée en zones rurales\n"
        response += "- Bande 20 (800 MHz): Excellente couverture, utilisée en Europe\n\n"
        
        response += "Bandes TDD (Time Division Duplex):\n"
        response += "- Bande 38 (2600 MHz TDD): Utilisée en Europe et Asie\n"
        response += "- Bande 40 (2300 MHz): Utilisée en Asie et Afrique\n\n"
        
        response += "Au Maroc, les opérateurs utilisent principalement les bandes 1 (2100 MHz), 3 (1800 MHz), 7 (2600 MHz), 8 (900 MHz) et 20 (800 MHz).\n\n"
        
        response += "Pour plus de détails sur une bande spécifique, posez une question comme:\n"
        response += "\"Quelles sont les caractéristiques de la bande 3?\" ou \"Quelle bande offre la meilleure couverture?\""
        
        return response
    
    def get_technique_acces_info(self, technique=None):
        """Obtient les informations sur les techniques d'accès LTE"""
        if technique and technique in self.techniques_acces:
            info = self.techniques_acces[technique]
            response = f"{info['nom']}\n\n"
            response += f"Description: {info['description']}\n\n"
            
            if "avantages" in info:
                response += "Avantages:\n"
                for avantage in info["avantages"]:
                    response += f"- {avantage}\n"
                response += "\n"
            
            if "parametres" in info:
                response += "Paramètres techniques:\n"
                for param, valeur in info["parametres"].items():
                    response += f"- {param.replace('_', ' ').capitalize()}: {valeur}\n"
                response += "\n"
            
            if "types" in info:
                response += "Types:\n"
                for type_tech in info["types"]:
                    response += f"- {type_tech}\n"
                response += "\n"
            
            if "configurations" in info:
                response += "Configurations possibles:\n"
                for config in info["configurations"]:
                    response += f"- {config}\n"
                response += "\n"
            
            if "categories" in info:
                response += "Catégories:\n"
                for categorie in info["categories"]:
                    response += f"- {categorie}\n"
                response += "\n"
            
            if "classes" in info:
                response += "Classes:\n"
                for classe in info["classes"]:
                    response += f"- {classe}\n"
                response += "\n"
            
            if "direction" in info:
                response += f"Direction: {info['direction']}"
            
            return response
        
        # Information générale sur les techniques d'accès
        response = "Techniques d'accès principales en LTE:\n\n"
        
        response += "1. OFDMA (Orthogonal Frequency Division Multiple Access):\n"
        response += "   - Utilisée en downlink (eNodeB vers UE)\n"
        response += "   - Divise le canal en sous-porteuses orthogonales\n"
        response += "   - Offre une bonne résistance aux interférences multi-trajets\n\n"
        
        response += "2. SC-FDMA (Single Carrier Frequency Division Multiple Access):\n"
        response += "   - Utilisée en uplink (UE vers eNodeB)\n"
        response += "   - Faible rapport puissance crête/puissance moyenne (PAPR)\n"
        response += "   - Réduit la consommation d'énergie des terminaux\n"
        response += "   - Réduit la consommation d'énergie des terminaux\n\n"
        
        response += "3. MIMO (Multiple Input Multiple Output):\n"
        response += "   - Utilise plusieurs antennes à l'émission et à la réception\n"
        response += "   - Augmente le débit et la fiabilité\n"
        response += "   - Configurations: 2x2, 4x4, 8x8\n\n"
        
        response += "4. Carrier Aggregation (Agrégation de porteuses):\n"
        response += "   - Combine plusieurs bandes de fréquences\n"
        response += "   - Augmente la bande passante disponible\n"
        response += "   - Introduite dans LTE-Advanced\n\n"
        
        response += "Pour plus de détails sur une technique spécifique, posez une question comme:\n"
        response += "\"Comment fonctionne l'OFDMA?\" ou \"Expliquez le MIMO\""
        
        return response
    
    def get_concept_info(self, concept=None):
        """Obtient les informations sur les concepts clés du LTE"""
        if concept and concept in self.concepts_cles:
            info = self.concepts_cles[concept]
            response = f"{info['nom']}\n\n"
            response += f"Description: {info['description']}\n\n"
            
            for key, value in info.items():
                if key not in ["nom", "description"]:
                    response += f"{key.capitalize()}:\n"
                    if isinstance(value, list):
                        for item in value:
                            response += f"- {item}\n"
                    else:
                        response += f"{value}\n"
                    response += "\n"
            
            return response
        
        # Information générale sur les concepts clés
        response = "Concepts clés du LTE:\n\n"
        
        response += "1. Handover:\n"
        response += "   - Transfert de connexion d'un eNodeB à un autre\n"
        response += "   - Types: X2 (direct), S1 (via réseau cœur)\n\n"
        
        response += "2. QoS (Quality of Service):\n"
        response += "   - Garantit différents niveaux de service\n"
        response += "   - Utilise des classes QCI pour différents types de trafic\n\n"
        
        response += "3. Scheduling (Ordonnancement):\n"
        response += "   - Allocation des ressources radio aux utilisateurs\n"
        response += "   - Basé sur les conditions du canal et les besoins en QoS\n\n"
        
        response += "4. HARQ (Hybrid Automatic Repeat Request):\n"
        response += "   - Combine correction d'erreurs et retransmission\n"
        response += "   - Améliore la fiabilité de la transmission\n\n"
        
        response += "Pour plus de détails sur un concept spécifique, posez une question comme:\n"
        response += "\"Comment fonctionne le handover?\" ou \"Expliquez la QoS en LTE\""
        
        return response
    
    def get_performance_info(self):
        """Obtient les informations sur les performances du LTE"""
        response = "Performances et capacités du LTE:\n\n"
        
        response += "Débits théoriques:\n"
        response += "- Downlink:\n"
        for cat, debit in self.performances["debits"]["downlink"].items():
            response += f"  • Catégorie {cat.split('_')[1]}: {debit}\n"
        response += "\n- Uplink:\n"
        for cat, debit in self.performances["debits"]["uplink"].items():
            response += f"  • Catégorie {cat.split('_')[1]}: {debit}\n"
        response += "\n"
        
        response += "Latence:\n"
        response += f"- Plan utilisateur: {self.performances['latence']['plan_utilisateur']}\n"
        response += f"- Plan contrôle: {self.performances['latence']['plan_controle']}\n\n"
        
        response += "Capacité:\n"
        response += f"- Utilisateurs actifs: {self.performances['capacite']['utilisateurs_actifs']}\n"
        response += f"- Utilisateurs connectés: {self.performances['capacite']['utilisateurs_connectes']}\n\n"
        
        response += "Mobilité:\n"
        response += f"- Vitesse supportée: {self.performances['mobilite']['vitesse_supportee']}\n\n"
        
        response += "Note: Les performances réelles dépendent de nombreux facteurs comme la qualité du signal, la charge du réseau, le terminal utilisé, etc."
        
        return response
    
    def compare_technologies(self, query):
        """Compare différentes technologies ou éléments"""
        normalized_query = self.normalize_text(query)
        
        # Comparaison OFDMA vs SC-FDMA
        if ("ofdma" in normalized_query and "sc-fdma" in normalized_query) or ("downlink" in normalized_query and "uplink" in normalized_query):
            response = "Comparaison entre OFDMA et SC-FDMA:\n\n"
            
            response += "OFDMA (Downlink):\n"
            response += "- Utilisé en downlink (eNodeB vers UE)\n"
            response += "- Divise le canal en sous-porteuses orthogonales\n"
            response += "- PAPR élevé (rapport puissance crête/puissance moyenne)\n"
            response += "- Très efficace spectralement\n"
            response += "- Bonne résistance aux interférences multi-trajets\n\n"
            
            response += "SC-FDMA (Uplink):\n"
            response += "- Utilisé en uplink (UE vers eNodeB)\n"
            response += "- Faible PAPR (économie d'énergie pour les terminaux)\n"
            response += "- Meilleure efficacité d'amplification\n"
            response += "- Légèrement moins efficace spectralement que l'OFDMA\n"
            response += "- Portée légèrement supérieure\n\n"
            
            response += "Raison de cette différence: Le SC-FDMA a été choisi pour l'uplink afin de réduire la consommation d'énergie des terminaux mobiles, qui fonctionnent sur batterie."
            
            return response
        
        # Comparaison FDD vs TDD
        if "fdd" in normalized_query and "tdd" in normalized_query:
            response = "Comparaison entre FDD et TDD en LTE:\n\n"
            
            response += "FDD (Frequency Division Duplex):\n"
            response += "- Utilise des bandes de fréquences séparées pour l'uplink et le downlink\n"
            response += "- Transmission et réception simultanées\n"
            response += "- Latence plus faible\n"
            response += "- Nécessite plus de spectre\n"
            response += "- Plus répandu dans le monde\n"
            response += "- Bandes principales: 1, 3, 7, 8, 20\n\n"
            
            response += "TDD (Time Division Duplex):\n"
            response += "- Utilise la même bande de fréquence pour l'uplink et le downlink\n"
            response += "- Alterne entre transmission et réception dans le temps\n"
            response += "- Latence légèrement plus élevée\n"
            response += "- Utilisation plus efficace du spectre\n"
            response += "- Flexibilité dans l'allocation uplink/downlink\n"
            response += "- Bandes principales: 38, 40, 41, 42\n\n"
            
            response += "Choix entre FDD et TDD: Dépend principalement du spectre disponible et des besoins en trafic asymétrique."
            
            return response
        
        # Comparaison des bandes de fréquences
        if "bande" in normalized_query and ("compare" in normalized_query or "difference" in normalized_query):
            response = "Comparaison des principales bandes de fréquences LTE:\n\n"
            
            response += "Bandes basses (< 1 GHz):\n"
            response += "- Bande 8 (900 MHz) et Bande 20 (800 MHz)\n"
            response += "- Avantages: Excellente couverture, bonne pénétration dans les bâtiments\n"
            response += "- Inconvénients: Capacité limitée (bande passante plus étroite)\n"
            response += "- Utilisation: Zones rurales, couverture étendue\n\n"
            
            response += "Bandes moyennes (1-2 GHz):\n"
            response += "- Bande 1 (2100 MHz) et Bande 3 (1800 MHz)\n"
            response += "- Avantages: Bon équilibre entre couverture et capacité\n"
            response += "- Inconvénients: Pénétration moyenne dans les bâtiments\n"
            response += "- Utilisation: Zones urbaines et suburbaines\n\n"
            
            response += "Bandes hautes (> 2 GHz):\n"
            response += "- Bande 7 (2600 MHz)\n"
            response += "- Avantages: Grande capacité (bande passante plus large)\n"
            response += "- Inconvénients: Couverture limitée, faible pénétration\n"
            response += "- Utilisation: Zones urbaines denses, hotspots\n\n"
            
            response += "Au Maroc, les opérateurs utilisent généralement une combinaison de ces bandes pour optimiser couverture et capacité."
            
            return response
        
        # Réponse par défaut
        return "Pour comparer des technologies ou éléments spécifiques, veuillez préciser votre question. Par exemple:\n- \"Comparez OFDMA et SC-FDMA\"\n- \"Quelle est la différence entre FDD et TDD?\"\n- \"Comparez les différentes bandes de fréquences\""
    
    def get_general_info(self):
        """Fournit des informations générales sur le LTE"""
        return """Informations générales sur le LTE (Long Term Evolution):

Le LTE est une technologie de réseau mobile de 4ème génération développée par le 3GPP (3rd Generation Partnership Project). Voici les aspects principaux:

1. Architecture:
   - E-UTRAN: Partie radio composée d'eNodeBs
   - EPC: Réseau cœur composé de MME, SGW, PGW, HSS et PCRF

2. Interfaces principales:
   - Uu: Entre UE et eNodeB
   - X2: Entre eNodeBs
   - S1: Entre eNodeB et réseau cœur

3. Techniques d'accès:
   - OFDMA en downlink
   - SC-FDMA en uplink
   - MIMO pour augmenter le débit et la fiabilité

4. Bandes de fréquences:
   - Multiples bandes de 700 MHz à 2.6 GHz
   - Modes FDD (bandes séparées) et TDD (même bande)

5. Performances:
   - Débits: Jusqu'à 300 Mbps en downlink (LTE standard)
   - Latence: 10-20 ms (plan utilisateur)
   - Support de la mobilité jusqu'à 350 km/h

Vous pouvez me poser des questions plus spécifiques sur n'importe lequel de ces aspects."""
    
    def process_query(self, query):
        """Traite la requête de l'utilisateur et génère une réponse"""
        # Enregistrer la question dans l'historique
        self.conversation_history.append({"user": query, "timestamp": datetime.now().strftime("%H:%M:%S")})

        # Normaliser et extraire les entités
        entities = self.extract_entities(query)

        # Determine response type for analytics
        response_type = "general"
        
        # Traiter les salutations et au revoir
        normalized_query = self.normalize_text(query)
        if re.search(r"\b(bonjour|salut|salam|hello|hi|hey)\b", normalized_query):
            response = "Bonjour! Je suis votre assistant LTE. Comment puis-je vous aider aujourd'hui?"
            response_type = "greeting"
            self.analytics.log_query(query, response_type, entities)
            self.conversation_history.append({"bot": response, "timestamp": datetime.now().strftime("%H:%M:%S")})
            return response

        if re.search(r"\b(au revoir|adieu|bye|salut|a\+|ciao)\b", normalized_query):
            response = "Au revoir! N'hésitez pas à revenir si vous avez d'autres questions sur le LTE."
            response_type = "farewell"
            self.analytics.log_query(query, response_type, entities)
            self.conversation_history.append({"bot": response, "timestamp": datetime.now().strftime("%H:%M:%S")})
            return response

        # Traiter les demandes d'aide ou d'informations générales
        if "aide" in normalized_query or "help" in normalized_query or (not any([entities[key] for key in entities if key != "element_specifique"])):
            response = self.get_general_info()
            response_type = "help"
            self.analytics.log_query(query, response_type, entities)
            self.conversation_history.append({"bot": response, "timestamp": datetime.now().strftime("%H:%M:%S")})
            return response

        # Traiter les comparaisons
        if entities["comparaison"]:
            response = self.compare_technologies(query)
            response_type = "comparison"
            self.analytics.log_query(query, response_type, entities)
            self.conversation_history.append({"bot": response, "timestamp": datetime.now().strftime("%H:%M:%S")})
            return response
        
        # Traiter les éléments spécifiques
        if entities["element_specifique"]:
            element_type = entities["element_specifique"]["type"]
            element_id = entities["element_specifique"]["id"]
            response_type = f"specific_{element_type}"

            if element_type == "architecture":
                response = self.get_architecture_info(element_id)
            elif element_type == "interfaces":
                response = self.get_interface_info(element_id)
            elif element_type == "frequences":
                response = self.get_frequence_info(element_id)
            elif element_type == "techniques_acces":
                response = self.get_technique_acces_info(element_id)
            elif element_type == "concepts":
                response = self.get_concept_info(element_id)

            self.analytics.log_query(query, response_type, entities)
            self.conversation_history.append({"bot": response, "timestamp": datetime.now().strftime("%H:%M:%S")})
            return response
        
        # Traiter les catégories générales
        if entities["architecture"]:
            response = self.get_architecture_info()
            response_type = "architecture"
            self.analytics.log_query(query, response_type, entities)
            self.conversation_history.append({"bot": response, "timestamp": datetime.now().strftime("%H:%M:%S")})
            return response

        if entities["interfaces"]:
            response = self.get_interface_info()
            response_type = "interfaces"
            self.analytics.log_query(query, response_type, entities)
            self.conversation_history.append({"bot": response, "timestamp": datetime.now().strftime("%H:%M:%S")})
            return response

        if entities["frequences"]:
            response = self.get_frequence_info()
            response_type = "frequences"
            self.analytics.log_query(query, response_type, entities)
            self.conversation_history.append({"bot": response, "timestamp": datetime.now().strftime("%H:%M:%S")})
            return response

        if entities["techniques_acces"]:
            response = self.get_technique_acces_info()
            response_type = "techniques_acces"
            self.analytics.log_query(query, response_type, entities)
            self.conversation_history.append({"bot": response, "timestamp": datetime.now().strftime("%H:%M:%S")})
            return response

        if entities["concepts"]:
            response = self.get_concept_info()
            response_type = "concepts"
            self.analytics.log_query(query, response_type, entities)
            self.conversation_history.append({"bot": response, "timestamp": datetime.now().strftime("%H:%M:%S")})
            return response

        if entities["performances"]:
            response = self.get_performance_info()
            response_type = "performances"
            self.analytics.log_query(query, response_type, entities)
            self.conversation_history.append({"bot": response, "timestamp": datetime.now().strftime("%H:%M:%S")})
            return response

        # Réponse par défaut
        response = "Je ne suis pas sûr de comprendre votre question. Pourriez-vous la reformuler ou préciser sur quel aspect du LTE vous souhaitez des informations? (architecture, interfaces, fréquences, techniques d'accès, etc.)"
        response_type = "unknown"
        self.analytics.log_query(query, response_type, entities)
        self.conversation_history.append({"bot": response, "timestamp": datetime.now().strftime("%H:%M:%S")})
        return response
    
    def save_conversation(self, filename="conversation_lte.json"):
        """Sauvegarde l'historique de la conversation dans un fichier JSON"""
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(self.conversation_history, f, ensure_ascii=False, indent=2)
        return f"Conversation sauvegardée dans {filename}"
