from __future__ import annotations

import httpx


NOMINATIM_REVERSE_URL = "https://nominatim.openstreetmap.org/reverse"


def reverse_geocode(lat: float, lng: float) -> dict | None:
    if not lat and not lng:
        return None

    try:
        response = httpx.get(
            NOMINATIM_REVERSE_URL,
            params={
                "lat": lat,
                "lon": lng,
                "format": "jsonv2",
                "zoom": 16,
                "addressdetails": 1,
            },
            headers={
                "User-Agent": "LocalLens/0.1 (local city discovery prototype)",
            },
            timeout=12.0,
        )
        response.raise_for_status()
    except httpx.HTTPError:
        return None

    return response.json()
