from __future__ import annotations

from typing import Any

import httpx

from errors import LocalLensError
from settings import get_required_env


GOOGLE_TEXT_SEARCH_URL = "https://places.googleapis.com/v1/places:searchText"

FIELD_MASK = ",".join(
    [
        "places.id",
        "places.displayName",
        "places.formattedAddress",
        "places.location",
        "places.rating",
        "places.userRatingCount",
        "places.priceLevel",
        "places.currentOpeningHours.openNow",
        "places.currentOpeningHours.weekdayDescriptions",
        "places.currentOpeningHours.nextOpenTime",
        "places.currentOpeningHours.nextCloseTime",
        "places.regularOpeningHours.weekdayDescriptions",
        "places.primaryTypeDisplayName",
        "places.editorialSummary",
        "places.shortFormattedAddress",
        "places.types",
        "places.websiteUri",
        "places.googleMapsUri",
        "places.businessStatus",
    ]
)

PRICE_LEVEL_MAP = {
    "PRICE_LEVEL_FREE": 0,
    "PRICE_LEVEL_INEXPENSIVE": 1,
    "PRICE_LEVEL_MODERATE": 2,
    "PRICE_LEVEL_EXPENSIVE": 3,
    "PRICE_LEVEL_VERY_EXPENSIVE": 4,
}


def _normalize_text_search_query(query: str, city: str, neighborhood: str | None, venue_type: str) -> str:
    location_bits = [bit for bit in [neighborhood, city] if bit and bit != "Global"]
    location = ", ".join(location_bits)

    if location and location.lower() not in query.lower():
        return f"{query} in {location}"

    if venue_type.lower() not in query.lower():
        return f"{venue_type} {query}"

    return query


def search_google_places(query: str, city: str, neighborhood: str | None, venue_type: str) -> list[dict[str, Any]]:
    api_key = get_required_env("GOOGLE_PLACES_API_KEY")
    text_query = _normalize_text_search_query(query, city, neighborhood, venue_type)

    payload = {
        "textQuery": text_query,
        "languageCode": "en",
        "pageSize": 10,
        "minRating": 3.8,
        "strictTypeFiltering": False,
    }

    try:
        response = httpx.post(
            GOOGLE_TEXT_SEARCH_URL,
            json=payload,
            headers={
                "Content-Type": "application/json",
                "X-Goog-Api-Key": api_key,
                "X-Goog-FieldMask": FIELD_MASK,
            },
            timeout=20.0,
        )
        response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        detail = exc.response.text
        status_code = 502
        try:
            payload = exc.response.json()
            error = payload.get("error", {})
            message = error.get("message", detail)
            status = error.get("status", "")

            if status == "PERMISSION_DENIED" and "SERVICE_DISABLED" in detail:
                raise LocalLensError(
                    "Google Places API is disabled for this Google Cloud project. Enable 'Places API (New)' for your project, wait a few minutes, and retry.",
                    status_code=503,
                ) from exc

            if exc.response.status_code == 403:
                status_code = 503
            raise LocalLensError(
                f"Google Places request failed: {message}",
                status_code=status_code,
            ) from exc
        except ValueError:
            pass
        raise LocalLensError(
            f"Google Places request failed with {exc.response.status_code}: {detail}",
            status_code=502,
        ) from exc
    except httpx.HTTPError as exc:
        raise LocalLensError(
            f"Could not reach Google Places: {exc}",
            status_code=502,
        ) from exc

    places = response.json().get("places", [])
    if not places:
        raise LocalLensError(
            "Google Places returned no matching venues for that query. Try a more specific place type or location.",
            status_code=404,
        )

    return places


def google_price_level_to_int(value: str | None) -> int:
    return PRICE_LEVEL_MAP.get(value or "", 0)
