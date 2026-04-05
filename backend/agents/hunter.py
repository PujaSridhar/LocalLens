from __future__ import annotations

from datetime import datetime

from models import ParsedQuery, Venue
from tools.foursquare import search_foursquare
from tools.nominatim import reverse_geocode
from tools.places import google_price_level_to_int, search_google_places


def _extract_city_from_address(short_address: str, full_address: str, fallback: str) -> str:
    candidates = [part.strip() for part in short_address.split(",") if part.strip()]
    if len(candidates) >= 2:
        return candidates[-1]

    full_parts = [part.strip() for part in full_address.split(",") if part.strip()]
    if len(full_parts) >= 2:
        return full_parts[-2]

    return fallback


def _extract_neighborhood_from_address(short_address: str, fallback: str) -> str:
    parts = [part.strip() for part in short_address.split(",") if part.strip()]
    if len(parts) >= 2:
        return parts[0]
    return fallback


def _today_weekday_description(place: dict) -> tuple[list[str], str | None]:
    opening_hours = place.get("currentOpeningHours") or place.get("regularOpeningHours") or {}
    descriptions = opening_hours.get("weekdayDescriptions") or []
    weekday_name = datetime.now().strftime("%A")

    for line in descriptions:
        if line.lower().startswith(weekday_name.lower()):
            return descriptions, line

    return descriptions, None


def _google_place_to_venue(place: dict, parsed: ParsedQuery) -> Venue:
    location = place.get("location", {})
    display_name = place.get("displayName", {}).get("text", "Unknown venue")
    short_address = place.get("shortFormattedAddress") or place.get("formattedAddress", "")
    full_address = place.get("formattedAddress", short_address or "Address unavailable")
    editorial_summary = place.get("editorialSummary", {}).get("text")
    type_display = place.get("primaryTypeDisplayName", {}).get("text") or parsed.venue_type
    tags = [part.replace("_", " ").lower() for part in place.get("types", [])]
    tags.extend(parsed.vibes)
    tags = list(dict.fromkeys(tag for tag in tags if tag))
    weekday_descriptions, opening_hours_today = _today_weekday_description(place)

    lat = float(location.get("latitude", 0.0) or 0.0)
    lng = float(location.get("longitude", 0.0) or 0.0)

    neighborhood = _extract_neighborhood_from_address(short_address, parsed.neighborhood or parsed.city)
    city = _extract_city_from_address(short_address, full_address, parsed.city)
    source_tags = ["google places"]

    osm_reverse = reverse_geocode(lat, lng)
    if osm_reverse:
        address = osm_reverse.get("address", {})
        city = (
            address.get("city")
            or address.get("town")
            or address.get("municipality")
            or address.get("village")
            or city
        )
        neighborhood = (
            address.get("suburb")
            or address.get("neighbourhood")
            or address.get("quarter")
            or neighborhood
        )
        source_tags.append("openstreetmap")

    highlights = []
    if editorial_summary:
        highlights.append(editorial_summary)
    if place.get("websiteUri"):
        highlights.append("Has a published website")
    if not highlights:
        highlights.append(f"Live result from Google Places for {parsed.city}")

    return Venue(
        id=place["id"],
        name=display_name,
        category=type_display,
        city=city,
        neighborhood=neighborhood,
        rating=float(place.get("rating", 0) or 0),
        review_count=int(place.get("userRatingCount", 0) or 0),
        price_level=google_price_level_to_int(place.get("priceLevel")),
        distance_text="Live search result",
        transit_text=short_address or place.get("formattedAddress", "Address unavailable"),
        open_now=bool(place.get("currentOpeningHours", {}).get("openNow", False)),
        tags=tags,
        highlights=highlights,
        address=full_address,
        lat=lat,
        lng=lng,
        source_notes=[
            "Google Places",
            place.get("googleMapsUri", ""),
        ],
        hidden_gem=0 < int(place.get("userRatingCount", 0) or 0) < 160,
        source="google_places",
        source_tags=source_tags,
        weekday_descriptions=weekday_descriptions,
        opening_hours_today=opening_hours_today,
        next_open_time=(place.get("currentOpeningHours") or {}).get("nextOpenTime"),
        next_close_time=(place.get("currentOpeningHours") or {}).get("nextCloseTime"),
    )


def _apply_foursquare_enrichment(venues: list[Venue], fsq_results: list[dict]) -> list[Venue]:
    if not fsq_results:
        return venues

    by_name = {venue.name.lower(): venue for venue in venues}
    for result in fsq_results:
        name = (result.get("name") or "").strip().lower()
        if not name or name not in by_name:
            continue

        venue = by_name[name]
        categories = [
            category.get("name", "").lower()
            for category in result.get("categories", [])
            if category.get("name")
        ]
        venue.tags = list(dict.fromkeys(venue.tags + categories))
        location = result.get("location", {})
        locality = location.get("locality")
        if locality:
            venue.city = locality
        neighborhood = location.get("neighborhood")
        if neighborhood:
            venue.neighborhood = neighborhood[0] if isinstance(neighborhood, list) else neighborhood
        venue.source_notes.append("Foursquare enrichment")
        if "foursquare" not in venue.source_tags:
            venue.source_tags.append("foursquare")

    return venues


def hunt_venues(parsed: ParsedQuery) -> list[Venue]:
    google_places = search_google_places(
        query=parsed.raw_query,
        city=parsed.city,
        neighborhood=parsed.neighborhood,
        venue_type=parsed.venue_type,
    )
    fsq_results = search_foursquare(
        query=parsed.raw_query,
        city=parsed.city,
        neighborhood=parsed.neighborhood,
        venue_type=parsed.venue_type,
    )

    venues = [_google_place_to_venue(place, parsed) for place in google_places]
    return _apply_foursquare_enrichment(venues, fsq_results)
