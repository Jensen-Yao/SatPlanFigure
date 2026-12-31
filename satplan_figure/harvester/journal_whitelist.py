"""Strict journal whitelist for SatPlanFigure.

Enforces content quality by admitting ONLY:
1. Nature / Science and official Nature/Science research subjournals (`nature-science`)
2. CAS Tier-1 Top journals in aerospace, remote sensing, operations research, MS&E, and optimization (`cas-1-top`)
3. CAS Tier-1 journals (`cas-1`)
4. Selected high-reputation CAS Tier-2 domain journals (`cas-2`, with stricter topical score threshold)
"""

from __future__ import annotations

import re
from typing import Dict, Optional, Tuple

# Normalized lowercase journal name -> (canonical_name, tier_id, strict_extra_score)
JOURNAL_NAME_MAP: Dict[str, Tuple[str, str, int]] = {
    # --- Tier S: Nature / Science & Subjournals ---
    "nature": ("Nature", "nature-science", 0),
    "science": ("Science", "nature-science", 0),
    "nature communications": ("Nature Communications", "nature-science", 1),
    "science advances": ("Science Advances", "nature-science", 1),
    "nature machine intelligence": ("Nature Machine Intelligence", "nature-science", 0),
    "nature computational science": ("Nature Computational Science", "nature-science", 0),
    "nature sustainability": ("Nature Sustainability", "nature-science", 0),
    "nature cities": ("Nature Cities", "nature-science", 0),
    "nature energy": ("Nature Energy", "nature-science", 1),
    "nature geoscience": ("Nature Geoscience", "nature-science", 1),
    "science robotics": ("Science Robotics", "nature-science", 0),
    "communications engineering": ("Communications Engineering", "nature-science", 0),
    "communications earth & environment": ("Communications Earth & Environment", "nature-science", 1),
    "communications earth and environment": ("Communications Earth & Environment", "nature-science", 1),
    "communications physics": ("Communications Physics", "nature-science", 2),
    "npj microgravity": ("npj Microgravity", "nature-science", 1),
    "npj space exploration": ("npj Space Exploration", "nature-science", 0),

    # --- Tier A+: CAS 1-Top (Aerospace / Satellite / Remote Sensing) ---
    "ieee transactions on aerospace and electronic systems": (
        "IEEE Transactions on Aerospace and Electronic Systems", "cas-1-top", 0
    ),
    "ieee transactions on geoscience and remote sensing": (
        "IEEE Transactions on Geoscience and Remote Sensing", "cas-1-top", 1
    ),
    "isprs journal of photogrammetry and remote sensing": (
        "ISPRS Journal of Photogrammetry and Remote Sensing", "cas-1-top", 1
    ),
    "remote sensing of environment": ("Remote Sensing of Environment", "cas-1-top", 1),
    "aerospace science and technology": ("Aerospace Science and Technology", "cas-1-top", 0),
    "chinese journal of aeronautics": ("Chinese Journal of Aeronautics", "cas-1-top", 0),
    "international journal of applied earth observation and geoinformation": (
        "International Journal of Applied Earth Observation and Geoinformation", "cas-1-top", 1
    ),
    "satellite navigation": ("Satellite Navigation", "cas-1-top", 0),

    # --- Tier A+: CAS 1-Top (Operations Research / MS&E / Scheduling / Optimization) ---
    "operations research": ("Operations Research", "cas-1-top", 0),
    "management science": ("Management Science", "cas-1-top", 0),
    "manufacturing & service operations management": (
        "Manufacturing & Service Operations Management", "cas-1-top", 0
    ),
    "manufacturing and service operations management": (
        "Manufacturing & Service Operations Management", "cas-1-top", 0
    ),
    "transportation science": ("Transportation Science", "cas-1-top", 0),
    "informs journal on computing": ("INFORMS Journal on Computing", "cas-1-top", 0),
    "european journal of operational research": ("European Journal of Operational Research", "cas-1-top", 0),
    "transportation research part b: methodological": ("Transportation Research Part B", "cas-1-top", 0),
    "transportation research part b": ("Transportation Research Part B", "cas-1-top", 0),
    "transportation research part c: emerging technologies": ("Transportation Research Part C", "cas-1-top", 0),
    "transportation research part c": ("Transportation Research Part C", "cas-1-top", 0),
    "transportation research part e: logistics and transportation review": (
        "Transportation Research Part E", "cas-1-top", 0
    ),
    "transportation research part e": ("Transportation Research Part E", "cas-1-top", 0),
    "omega": ("Omega", "cas-1-top", 0),
    "ieee transactions on evolutionary computation": (
        "IEEE Transactions on Evolutionary Computation", "cas-1-top", 0
    ),
    "ieee transactions on cybernetics": ("IEEE Transactions on Cybernetics", "cas-1-top", 0),
    "ieee transactions on systems, man, and cybernetics: systems": (
        "IEEE Transactions on Systems, Man, and Cybernetics: Systems", "cas-1-top", 0
    ),
    "swarm and evolutionary computation": ("Swarm and Evolutionary Computation", "cas-1-top", 0),
    "expert systems with applications": ("Expert Systems with Applications", "cas-1-top", 1),
    "knowledge-based systems": ("Knowledge-Based Systems", "cas-1-top", 1),
    "ieee transactions on wireless communications": (
        "IEEE Transactions on Wireless Communications", "cas-1-top", 1
    ),
    "ieee journal on selected areas in communications": (
        "IEEE Journal on Selected Areas in Communications", "cas-1-top", 1
    ),
    "ieee transactions on intelligent transportation systems": (
        "IEEE Transactions on Intelligent Transportation Systems", "cas-1-top", 1
    ),
    "ieee transactions on mobile computing": (
        "IEEE Transactions on Mobile Computing", "cas-1-top", 1
    ),
    "ieee network": ("IEEE Network", "cas-1-top", 1),
    "ieee wireless communications": ("IEEE Wireless Communications", "cas-1-top", 1),
    "ieee communications surveys & tutorials": ("IEEE Communications Surveys & Tutorials", "cas-1-top", 1),
    "information sciences": ("Information Sciences", "cas-1-top", 1),
    "information fusion": ("Information Fusion", "cas-1-top", 1),

    # --- Tier A: CAS 1 (Core Tier-1 Journals) ---
    "computers & operations research": ("Computers & Operations Research", "cas-1", 0),
    "computers and operations research": ("Computers & Operations Research", "cas-1", 0),
    "acta astronautica": ("Acta Astronautica", "cas-1", 0),
    "astrodynamics": ("Astrodynamics", "cas-1", 0),
    "euro journal on transportation and logistics": ("EURO Journal on Transportation and Logistics", "cas-1", 0),
    "or spectrum": ("OR Spectrum", "cas-1", 0),
    "iise transactions": ("IISE Transactions", "cas-1", 0),
    "computers & industrial engineering": ("Computers & Industrial Engineering", "cas-1", 0),
    "computers and industrial engineering": ("Computers & Industrial Engineering", "cas-1", 0),
    "international journal of production research": ("International Journal of Production Research", "cas-1", 0),
    "international journal of digital earth": ("International Journal of Digital Earth", "cas-1", 0),
    "geo-spatial information science": ("Geo-spatial Information Science", "cas-1", 0),
    "engineering applications of artificial intelligence": (
        "Engineering Applications of Artificial Intelligence", "cas-1", 1
    ),
    "applied soft computing": ("Applied Soft Computing", "cas-1", 1),
    "reliability engineering & system safety": ("Reliability Engineering & System Safety", "cas-1", 1),
    "ieee internet of things journal": ("IEEE Internet of Things Journal", "cas-1", 1),
    "ieee transactions on vehicular technology": ("IEEE Transactions on Vehicular Technology", "cas-1", 1),
    "ieee transactions on communications": ("IEEE Transactions on Communications", "cas-1", 1),
    "ieee transactions on network and service management": (
        "IEEE Transactions on Network and Service Management", "cas-1", 1
    ),
    "ieee transactions on automation science and engineering": (
        "IEEE Transactions on Automation Science and Engineering", "cas-1", 0
    ),

    # --- Tier B: CAS 2 (High-Relevance Domain Journals, Strict Relevance Filter) ---
    "ieee journal of selected topics in applied earth observations and remote sensing": (
        "IEEE JSTARS", "cas-2", 1
    ),
    "advances in space research": ("Advances in Space Research", "cas-2", 1),
    "gps solutions": ("GPS Solutions", "cas-2", 1),
    "space: science & technology": ("Space: Science & Technology", "cas-2", 0),
    "space science & technology": ("Space: Science & Technology", "cas-2", 0),
    "journal of aerospace information systems": ("Journal of Aerospace Information Systems", "cas-2", 0),
    "annals of operations research": ("Annals of Operations Research", "cas-2", 0),
    "journal of heuristics": ("Journal of Heuristics", "cas-2", 0),
    "journal of scheduling": ("Journal of Scheduling", "cas-2", 0),
    "flexible services and manufacturing journal": ("Flexible Services and Manufacturing Journal", "cas-2", 0),
    "journal of combinatorial optimization": ("Journal of Combinatorial Optimization", "cas-2", 0),
    "memetic computing": ("Memetic Computing", "cas-2", 0),
    "complex & intelligent systems": ("Complex & Intelligent Systems", "cas-2", 1),
    "engineering optimization": ("Engineering Optimization", "cas-2", 1),
    "aerospace": ("Aerospace", "cas-2", 2),
    "remote sensing": ("Remote Sensing", "cas-2", 2),
}

ISSN_MAP: Dict[str, Tuple[str, str, int]] = {
    "0028-0836": ("Nature", "nature-science", 0),
    "1476-4687": ("Nature", "nature-science", 0),
    "0036-8075": ("Science", "nature-science", 0),
    "1095-9203": ("Science", "nature-science", 0),
    "2041-1723": ("Nature Communications", "nature-science", 1),
    "2375-2548": ("Science Advances", "nature-science", 1),
    "2522-5839": ("Nature Machine Intelligence", "nature-science", 0),
    "2731-3395": ("Communications Engineering", "nature-science", 0),
    "2662-4435": ("Communications Earth & Environment", "nature-science", 1),
    "0018-9251": ("IEEE Transactions on Aerospace and Electronic Systems", "cas-1-top", 0),
    "1557-9603": ("IEEE Transactions on Aerospace and Electronic Systems", "cas-1-top", 0),
    "0196-2892": ("IEEE Transactions on Geoscience and Remote Sensing", "cas-1-top", 1),
    "1558-0644": ("IEEE Transactions on Geoscience and Remote Sensing", "cas-1-top", 1),
    "0924-2716": ("ISPRS Journal of Photogrammetry and Remote Sensing", "cas-1-top", 1),
    "0034-4257": ("Remote Sensing of Environment", "cas-1-top", 1),
    "1270-9638": ("Aerospace Science and Technology", "cas-1-top", 0),
    "1000-9361": ("Chinese Journal of Aeronautics", "cas-1-top", 0),
    "1569-8432": ("International Journal of Applied Earth Observation and Geoinformation", "cas-1-top", 1),
    "1872-826X": ("International Journal of Applied Earth Observation and Geoinformation", "cas-1-top", 1),
    "2662-1363": ("Satellite Navigation", "cas-1-top", 0),
    "0030-364X": ("Operations Research", "cas-1-top", 0),
    "1526-5463": ("Operations Research", "cas-1-top", 0),
    "0025-1909": ("Management Science", "cas-1-top", 0),
    "1526-5501": ("Management Science", "cas-1-top", 0),
    "0377-2217": ("European Journal of Operational Research", "cas-1-top", 0),
    "0041-1655": ("Transportation Science", "cas-1-top", 0),
    "1091-9856": ("INFORMS Journal on Computing", "cas-1-top", 0),
    "0305-0548": ("Computers & Operations Research", "cas-1", 0),
    "0094-5765": ("Acta Astronautica", "cas-1", 0),
    "1753-8947": ("International Journal of Digital Earth", "cas-1", 0),
    "1753-8955": ("International Journal of Digital Earth", "cas-1", 0),
    "1009-5020": ("Geo-spatial Information Science", "cas-1", 0),
    "1993-5153": ("Geo-spatial Information Science", "cas-1", 0),
    "1089-778X": ("IEEE Transactions on Evolutionary Computation", "cas-1-top", 0),
    "2210-6502": ("Swarm and Evolutionary Computation", "cas-1-top", 0),
    "0305-0483": ("Omega", "cas-1-top", 0),
    "0957-4174": ("Expert Systems with Applications", "cas-1-top", 1),
    "0950-7051": ("Knowledge-Based Systems", "cas-1-top", 1),
    "0360-8352": ("Computers & Industrial Engineering", "cas-1", 0),
    "0020-7543": ("International Journal of Production Research", "cas-1", 0),
    "1939-1404": ("IEEE JSTARS", "cas-2", 1),
    "2151-1535": ("IEEE JSTARS", "cas-2", 1),
    "0273-1177": ("Advances in Space Research", "cas-2", 1),
    "2692-7659": ("Space: Science & Technology", "cas-2", 0),
    "2072-4292": ("Remote Sensing", "cas-2", 3),
}


def normalize_venue_name(name: str) -> str:
    s = (name or "").strip().lower()
    s = re.sub(r"\s+", " ", s)
    return s


def match_journal(venue_name: Optional[str], issns: Optional[list[str]] = None) -> Optional[Tuple[str, str, int]]:
    """Verify if a venue belongs to the strict top-journal whitelist.

    Returns (canonical_journal_name, tier_id, extra_relevance_threshold) or None.
    """
    if issns:
        for issn in issns:
            clean = issn.strip().upper()
            if clean in ISSN_MAP:
                return ISSN_MAP[clean]
    if venue_name:
        norm = normalize_venue_name(venue_name)
        if norm in JOURNAL_NAME_MAP:
            return JOURNAL_NAME_MAP[norm]
    return None
