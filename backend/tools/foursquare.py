from __future__ import annotations

from typing import Any

import httpx

from settings import get_optional_env


FOURSQUARE_SEARCH_URL = "https://api.foursquare.com/v3/places/search"


def search_foursquare(query: str, city: str, neighborhood: str | None, venue_type: str) -> list[dict[str, Any]]:
    api_key = get_optional_env("FOURSQUARE_API_KEY")
    if not api_key:
        return []

    near = ", ".join([bit for bit in [neighborhood, city] if bit and bit != "Global"])
    query_text = venue_type if venue_type.lower() in query.lower() else f"{venue_type} {query}"

    try:
        response = httpx.get(
            FOURSQUARE_SEARCH_URL,
            params={
                "query": query_text,
                "near": near or city,
                "limit": 10,
                "sort": "RATING",
            },
            headers={
                "Authorization": api_key,
                "Accept": "application/json",
            },
            timeout=20.0,
        )
        response.raise_for_status()
    except httpx.HTTPError:
        return []

    return response.json().get("results", [])
