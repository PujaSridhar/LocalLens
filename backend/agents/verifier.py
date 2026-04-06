from __future__ import annotations

from models import ParsedQuery, RankedVenue, Venue


def _score_venue(parsed: ParsedQuery, venue: Venue) -> float:
    score = 50.0

    if venue.open_now:
        score += 10

    if parsed.neighborhood and venue.neighborhood == parsed.neighborhood:
        score += 16

    score += min(venue.rating * 4, 20)

    matched_vibes = set(parsed.vibes).intersection(set(venue.tags + venue.highlights))
    score += len(matched_vibes) * 6

    if "independent business" in parsed.constraints and "independent" in venue.tags:
        score += 12

    if "laptop friendly" in parsed.constraints and "laptops" in venue.tags:
        score += 8

    if "budget aware" in parsed.constraints and venue.price_level <= 2:
        score += 6

    if venue.hidden_gem:
        score += 5

    return round(min(score, 100.0), 1)


def _build_reason(parsed: ParsedQuery, venue: Venue) -> str:
    lead = "Strong match"
    if venue.match_score >= 92:
        lead = "Excellent fit"
    elif venue.match_score < 80:
        lead = "Promising option"

    signals = []

    if parsed.neighborhood and venue.neighborhood.lower() == parsed.neighborhood.lower():
        signals.append(f"right in {venue.neighborhood}")
    elif venue.neighborhood:
        signals.append(f"close to {venue.neighborhood}")

    if "independent business" in parsed.constraints:
        signals.append("reads local rather than chain-led")

    if "laptop friendly" in parsed.constraints:
        if "laptops" in venue.tags:
            signals.append("looks workable for a laptop session")
        else:
            signals.append("worth checking for laptop comfort before you go")

    if parsed.occasion == "date night":
        signals.append("has date-night energy")

    if "art" in parsed.vibes:
        signals.append("has some visual personality")

    if venue.open_now:
        signals.append("open now")

    if not signals:
        signals.append(f"good alignment with your {venue.category.lower()} search")

    standout = venue.highlights[0] if venue.highlights else f"well-reviewed {venue.category.lower()} result"
    return f"{lead} for this search: {', '.join(signals)}. Standout detail: {standout}."


def verify_and_rank(parsed: ParsedQuery, venues: list[Venue]) -> list[RankedVenue]:
    ranked = []

    for venue in venues:
        match_score = _score_venue(parsed, venue)
        caution = None
        if venue.review_count > 1500:
            caution = "Popular enough that peak hours may feel busy."
        elif parsed.neighborhood and venue.neighborhood != parsed.neighborhood:
            caution = f"Great option, but outside {parsed.neighborhood}."

        ranked.append(
            RankedVenue(
                **venue.model_dump(),
                match_score=match_score,
                reason="",
                caution=caution,
            )
        )

    for venue in ranked:
        venue.reason = _build_reason(parsed, venue)

    ranked.sort(key=lambda item: item.match_score, reverse=True)
    return ranked[:3]
