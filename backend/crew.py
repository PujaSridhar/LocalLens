from __future__ import annotations

from agents.hunter import hunt_venues
from agents.interpreter import interpret_query
from agents.verifier import verify_and_rank
from agents.whisperer import build_neighborhood_snapshot
from models import AgentTrace, SearchResponse


def run_locallens_crew(query: str) -> SearchResponse:
    parsed = interpret_query(query)
    hunted = hunt_venues(parsed)

    if hunted and parsed.city == "Global":
        parsed.city = hunted[0].city

    if hunted and not parsed.neighborhood and hunted[0].neighborhood:
        parsed.neighborhood = hunted[0].neighborhood

    ranked = verify_and_rank(parsed, hunted)
    snapshot = build_neighborhood_snapshot(parsed, ranked)

    trace = [
        AgentTrace(
            agent="interpreter",
            summary=f"Turned the request into a {parsed.venue_type.lower()} search in {parsed.city}.",
        ),
        AgentTrace(
            agent="hunter",
            summary=f"Gathered {len(hunted)} live venue candidates from Google Places and optional Foursquare enrichment.",
        ),
        AgentTrace(
            agent="verifier",
            summary="Ranked candidates by vibe match, locality, practicality, and review strength.",
        ),
        AgentTrace(
            agent="whisperer",
            summary=f"Built a neighborhood snapshot for {snapshot.neighborhood}.",
        ),
    ]

    return SearchResponse(
        parsed_query=parsed,
        venues=ranked,
        neighborhood=snapshot,
        agent_trace=trace,
    )
