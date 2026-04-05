from __future__ import annotations

from typing import List, Literal

from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=8, max_length=600)


class ParsedQuery(BaseModel):
    raw_query: str
    city: str
    neighborhood: str | None = None
    venue_type: str
    vibes: List[str] = Field(default_factory=list)
    constraints: List[str] = Field(default_factory=list)
    dealbreakers: List[str] = Field(default_factory=list)
    occasion: str | None = None


class Venue(BaseModel):
    id: str
    name: str
    category: str
    city: str
    neighborhood: str
    rating: float
    review_count: int
    price_level: int
    distance_text: str
    transit_text: str
    open_now: bool
    tags: List[str]
    highlights: List[str]
    address: str
    lat: float
    lng: float
    source_notes: List[str] = Field(default_factory=list)
    hidden_gem: bool = False
    source: str = "unknown"
    source_tags: List[str] = Field(default_factory=list)
    weekday_descriptions: List[str] = Field(default_factory=list)
    opening_hours_today: str | None = None
    next_open_time: str | None = None
    next_close_time: str | None = None


class RankedVenue(Venue):
    match_score: float
    reason: str
    caution: str | None = None


class NeighborhoodSnapshot(BaseModel):
    neighborhood: str
    city: str
    vibe: str
    known_for: List[str]
    tips: List[str]
    caution: str | None = None


class AgentTrace(BaseModel):
    agent: Literal["interpreter", "hunter", "verifier", "whisperer"]
    summary: str


class SearchResponse(BaseModel):
    parsed_query: ParsedQuery
    venues: List[RankedVenue]
    neighborhood: NeighborhoodSnapshot
    agent_trace: List[AgentTrace]
