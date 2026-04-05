from __future__ import annotations

import re

from models import ParsedQuery


VENUE_KEYWORDS = {
    "coffee": "Coffee Shop",
    "cafe": "Coffee Shop",
    "espresso": "Coffee Shop",
    "brunch": "Brunch",
    "breakfast": "Brunch",
    "dinner": "Dinner",
    "restaurant": "Dinner",
    "bar": "Bar",
    "cocktail": "Bar",
    "bookstore": "Bookstore",
    "bakery": "Bakery",
}

VIBE_WORDS = [
    "cozy",
    "quiet",
    "independent",
    "nothing corporate",
    "art",
    "friendly",
    "romantic",
    "sunny",
    "local",
    "hidden gem",
    "work",
    "laptop",
    "date night",
    "casual",
    "serious",
    "trendy",
    "warm",
    "cheap",
]

CITY_PATTERNS = [
    r"\bin\s+([A-Z][A-Za-z.\-]*(?:\s+[A-Z][A-Za-z.\-]*){0,3})\b",
    r"\bmoved to\s+([A-Z][A-Za-z.\-]*(?:\s+[A-Z][A-Za-z.\-]*){0,3})\b",
]

NEIGHBORHOOD_PATTERNS = [
    r"\bnear\s+([A-Z][A-Za-z.\-]*(?:\s+[A-Z][A-Za-z.\-]*){0,3})\b",
    r"\baround\s+([A-Z][A-Za-z.\-]*(?:\s+[A-Z][A-Za-z.\-]*){0,3})\b",
    r"\bin\s+the\s+([A-Z][A-Za-z.\-]*(?:\s+[A-Z][A-Za-z.\-]*){0,3})\s+(?:area|district|neighborhood|quarter)\b",
]

NEIGHBORHOOD_HINTS = {
    "area",
    "district",
    "neighborhood",
    "quarter",
    "side",
    "center",
    "downtown",
    "uptown",
    "midtown",
    "old town",
}

STOP_LOCATIONS = {"I", "Need", "Show", "Find", "Looking"}


def _extract_city(query: str) -> str:
    for pattern in CITY_PATTERNS:
        match = re.search(pattern, query)
        if not match:
            continue

        location = match.group(1).strip(" ,.")
        if location in STOP_LOCATIONS:
            continue
        return location.title()
    return "Global"


def _extract_neighborhood(query: str) -> str | None:
    for pattern in NEIGHBORHOOD_PATTERNS:
        match = re.search(pattern, query)
        if not match:
            continue
        location = match.group(1).strip(" ,.")
        if location in STOP_LOCATIONS:
            continue
        return location.title()
    return None


def _normalize_city_and_neighborhood(query: str) -> tuple[str, str | None]:
    city = _extract_city(query)
    neighborhood = _extract_neighborhood(query)

    if city == "Global" and neighborhood:
        lower_location = neighborhood.lower()
        if any(hint in lower_location for hint in NEIGHBORHOOD_HINTS):
            return "Global", neighborhood

    if city != "Global" and any(
        phrase in query.lower()
        for phrase in [f"{city.lower()} area", f"{city.lower()} neighborhood"]
    ):
        neighborhood = city

    return city, neighborhood


def interpret_query(query: str) -> ParsedQuery:
    normalized = query.lower()
    city, neighborhood = _normalize_city_and_neighborhood(query)

    venue_type = "Place"
    for key, value in VENUE_KEYWORDS.items():
        if re.search(rf"\b{re.escape(key)}\b", normalized):
            venue_type = value
            break

    vibes = [word for word in VIBE_WORDS if word in normalized]
    constraints = []
    dealbreakers = []

    if "nothing corporate" in normalized or "not corporate" in normalized or "not a chain" in normalized:
        constraints.append("independent business")
        dealbreakers.append("chain feel")

    if "work" in normalized or "laptop" in normalized:
        constraints.append("laptop friendly")

    if "cheap" in normalized or "not too expensive" in normalized or "budget" in normalized:
        constraints.append("budget aware")

    occasion = None
    if "date" in normalized:
        occasion = "date night"
    elif "moved" in normalized or "just moved" in normalized:
        occasion = "new in town"
    elif "friend" in normalized or "out of town" in normalized:
        occasion = "hosting a friend"

    return ParsedQuery(
        raw_query=query,
        city=city,
        neighborhood=neighborhood,
        venue_type=venue_type,
        vibes=vibes,
        constraints=constraints,
        dealbreakers=dealbreakers,
        occasion=occasion,
    )
