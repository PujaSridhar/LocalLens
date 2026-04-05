from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from models import NeighborhoodSnapshot, ParsedQuery, RankedVenue


def _extract_time_window(hours_line: str | None) -> tuple[str | None, str | None]:
    if not hours_line:
        return None, None

    match = re.search(
        r":\s+(.+?)\s+[–-]\s+(.+)$",
        hours_line,
    )
    if not match:
        if "open 24 hours" in hours_line.lower():
            return "Open 24 hours", "Open 24 hours"
        return None, None

    return match.group(1).strip(), match.group(2).strip()


def _best_visit_tip(parsed: ParsedQuery, venues: list[RankedVenue]) -> str:
    top = venues[0]
    opens, closes = _extract_time_window(top.opening_hours_today)

    if parsed.venue_type == "Coffee Shop":
        if "laptop friendly" in parsed.constraints:
            if opens:
                return f"Best vibe window: soon after opening at {top.name}, before the room shifts into its louder mid-morning rhythm."
            return "Best vibe window: early morning or mid-afternoon, when coffee spots are more likely to feel calm enough to work from."
        return "Best vibe window: earlier in the day, before the coffee rush turns the room into a quick in-and-out stop."

    if parsed.venue_type in {"Bar", "Dinner"}:
        if parsed.occasion == "date night":
            return "Best vibe window: after the early dinner wave, when the room feels more atmospheric and less transactional."
        return "Best vibe window: later evening, when the strongest bar-and-dinner spots usually settle into their real personality."

    if opens and closes:
        return f"Best vibe window: between {opens} and {closes}, based on the top live match returned here."

    return "Best vibe window: avoid the first rush after opening and aim for the calmer middle stretch."


def _worst_visit_tip(parsed: ParsedQuery, venues: list[RankedVenue]) -> str:
    if parsed.venue_type == "Coffee Shop":
        return "Worst vibe window: late morning into lunch, when cozy coffee shops usually feel busiest and least laptop-friendly."
    if parsed.venue_type in {"Bar", "Dinner"} and parsed.occasion == "date night":
        return "Worst vibe window: right at peak dinner or happy hour, when the room is more crowded than intimate."
    if parsed.venue_type in {"Brunch", "Bakery"}:
        return "Worst vibe window: the classic weekend rush, when lines are longer and the experience feels more hectic than warm."
    return "Worst vibe window: the main peak period, when the room is most likely to feel louder and less aligned with your original prompt."


def _vigilance_tip(venues: list[RankedVenue]) -> str:
    early_closing = [venue for venue in venues if venue.opening_hours_today and any(token in venue.opening_hours_today for token in ["5:00 PM", "6:00 PM", "7:00 PM"])]
    if early_closing:
        return "Be vigilant about hours: at least one of the top matches appears to close earlier than an all-day hangout spot, so check before committing."

    if not any(venue.open_now for venue in venues):
        return "Be vigilant about timing: none of the top returned places show as open right now, so this area may only fit your vibe at a different hour."

    return "Be vigilant about the exact room mood: a strong result can still feel wrong if you arrive during the busiest service window."


def _mismatch_tip(parsed: ParsedQuery, venues: list[RankedVenue]) -> str:
    if parsed.venue_type == "Coffee Shop" and "laptop friendly" in parsed.constraints:
        return "If you want a work-from-cafe vibe, avoid arriving when the room is in takeaway mode or weekend social mode."
    if parsed.occasion == "date night":
        return "If you want intimacy, avoid the loudest turnover window when the room reads more busy than romantic."
    return "The vibe will slip furthest from your prompt during the busiest turnover hour, when practicality tends to overpower atmosphere."


def _hours_tip(venues: list[RankedVenue]) -> str | None:
    top = venues[0]
    if top.opening_hours_today:
        return f"Today at {top.name}: {top.opening_hours_today}."
    return None


def build_neighborhood_snapshot(parsed: ParsedQuery, venues: list[RankedVenue]) -> NeighborhoodSnapshot:
    neighborhood = parsed.neighborhood or (venues[0].neighborhood if venues else "Selected area")
    city = venues[0].city if venues else parsed.city

    tag_counter = Counter()
    for venue in venues:
        tag_counter.update(tag for tag in venue.tags if tag and len(tag) > 2)

    top_tags = [tag.replace("_", " ") for tag, _ in tag_counter.most_common(4)]
    known_for = top_tags or [parsed.venue_type.lower(), "local activity", "well-reviewed spots"]

    vibe_bits = parsed.vibes[:3] or top_tags[:3] or ["lively", "local"]
    vibe = (
        f"{neighborhood} in {city} currently reads as "
        + ", ".join(vibe_bits)
        + ", based on the live venues that best matched this search."
    )

    tips = []
    if venues:
        hours_tip = _hours_tip(venues)
        if hours_tip:
            tips.append(hours_tip)
        tips.extend(
            [
                _best_visit_tip(parsed, venues),
                _worst_visit_tip(parsed, venues),
                _mismatch_tip(parsed, venues),
                _vigilance_tip(venues),
            ]
        )

    caution = None
    if venues and not any(venue.open_now for venue in venues):
        caution = "None of the top returned venues show as open right now."

    return NeighborhoodSnapshot(
        neighborhood=neighborhood,
        city=city,
        vibe=vibe,
        known_for=known_for,
        tips=tips,
        caution=caution,
    )
