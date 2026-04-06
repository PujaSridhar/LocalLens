import { useEffect, useRef, useState } from "react";
import { LoadingState } from "./components/LoadingState";
import { MapView } from "./components/MapView";
import { NeighborhoodCard } from "./components/NeighborhoodCard";
import { SearchBar } from "./components/SearchBar";
import { VenueCard } from "./components/VenueCard";

const DEFAULT_QUERY = "";
const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://localhost:8000").replace(/\/$/, "");
const SEARCH_URL = `${API_BASE_URL}/api/search`;
const HEALTH_URL = `${API_BASE_URL}/api/health`;
const SHARE_PARAM = "shared";

const FALLBACK_DATA = {
  parsed_query: {
    raw_query: "",
    city: "",
    neighborhood: null,
    venue_type: "",
    vibes: [],
    constraints: [],
    dealbreakers: [],
    occasion: null,
  },
  venues: [],
  neighborhood: null,
  agent_trace: [],
};

export default function App() {
  const [query, setQuery] = useState(DEFAULT_QUERY);
  const [result, setResult] = useState(FALLBACK_DATA);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const [backendStatus, setBackendStatus] = useState("idle");
  const [shareStatus, setShareStatus] = useState("");
  const warmupPromiseRef = useRef(null);
  const loadingRef = useRef(null);
  const resultsRef = useRef(null);

  async function wakeBackend(timeoutMs = 25000) {
    if (warmupPromiseRef.current) {
      return warmupPromiseRef.current;
    }

    const controller = new AbortController();
    const timeoutId = window.setTimeout(() => controller.abort(), timeoutMs);
    setBackendStatus("waking");

    warmupPromiseRef.current = fetch(HEALTH_URL, {
      method: "GET",
      mode: "cors",
      signal: controller.signal,
      cache: "no-store",
    })
      .then((response) => {
        if (!response.ok) {
          throw new Error("Backend wake-up failed.");
        }
        setBackendStatus("ready");
      })
      .catch(() => {
        setBackendStatus("offline");
      })
      .finally(() => {
        window.clearTimeout(timeoutId);
        warmupPromiseRef.current = null;
      });

    return warmupPromiseRef.current;
  }

  useEffect(() => {
    wakeBackend(12000);
  }, []);

  useEffect(() => {
    const url = new URL(window.location.href);
    const sharedState = url.searchParams.get(SHARE_PARAM);

    if (!sharedState) {
      return;
    }

    try {
      const parsedState = JSON.parse(decodeURIComponent(sharedState));
      if (parsedState?.venues?.length) {
        setResult(parsedState);
      }
    } catch {
      // Ignore malformed shared state.
    }
  }, []);

  const hasResults = result.venues.length > 0 && result.neighborhood;
  const locationLabel = result.parsed_query.neighborhood || result.parsed_query.city;
  const topVenue = result.venues[0];

  useEffect(() => {
    if (isLoading) {
      loadingRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }, [isLoading]);

  useEffect(() => {
    if (hasResults && !isLoading) {
      resultsRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }, [hasResults, isLoading]);

  async function handleSubmit(event) {
    event.preventDefault();
    setIsLoading(true);
    setError("");
    setShareStatus("");

    try {
      await wakeBackend(25000);

      const response = await fetch(SEARCH_URL, {
        method: "POST",
        mode: "cors",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ query }),
      });

      if (!response.ok) {
        const errorBody = await response.json().catch(() => null);
        throw new Error(errorBody?.detail || "Search failed");
      }

      const data = await response.json();
      setResult(data);
      const url = new URL(window.location.href);
      url.searchParams.set(SHARE_PARAM, encodeURIComponent(JSON.stringify(data)));
      window.history.replaceState({}, "", url.toString());
    } catch (submissionError) {
      setError(
        submissionError.message ||
          "Backend not reachable yet. If this is Render waking from sleep, wait a few seconds and try again."
      );
    } finally {
      setIsLoading(false);
    }
  }

  async function handleShareResults() {
    if (!hasResults) {
      return;
    }

    const lines = result.venues.map(
      (venue, index) => `${index + 1}. ${venue.name} — ${venue.neighborhood} — ${venue.reason}`
    );
    const shareText = [
      `LocalLens picks for ${locationLabel}`,
      ...lines,
      `Neighborhood snapshot: ${result.neighborhood.vibe}`,
    ].join("\n");
    const shareUrl = new URL(window.location.href);
    shareUrl.searchParams.set(SHARE_PARAM, encodeURIComponent(JSON.stringify(result)));

    try {
      if (navigator.share) {
        await navigator.share({
          title: `LocalLens picks for ${locationLabel}`,
          text: shareText,
          url: shareUrl.toString(),
        });
        setShareStatus("Shared.");
        return;
      }

      await navigator.clipboard.writeText(`${shareText}\n${shareUrl.toString()}`);
      setShareStatus("Copied shortlist link to clipboard.");
    } catch {
      setShareStatus("Could not share right now.");
    }
  }

  return (
    <div className="page-shell">
      <div className="background-wash background-wash-left" />
      <div className="background-wash background-wash-right" />

      <main className="app-shell">
        <section className="hero-card">
          <div className="hero-copy">
            <p className="eyebrow">Find your place, know your city</p>
            <h1>Search your city the way people actually think.</h1>
            <p className="hero-text">
              Describe a vibe, a need, or a moment. LocalLens turns that into a shortlist of local spots
              and tells you what the neighborhood around them actually feels like.
            </p>
          </div>
          <div className="hero-side">
            <div className="hero-stat">
              <strong>1 sentence in</strong>
              <span>Warm, ranked, sourced picks out</span>
            </div>
            <div className="hero-stat">
              <strong>Small-business first</strong>
              <span>Built to surface places chains usually bury</span>
            </div>
            <div className="hero-stat hero-stat-accent">
              <strong>Live city view</strong>
              <span>Mapped against real coordinates from the returned shortlist</span>
            </div>
          </div>
        </section>

        <SearchBar
          query={query}
          onQueryChange={setQuery}
          onSubmit={handleSubmit}
          isLoading={isLoading}
          backendStatus={backendStatus}
          hasResults={hasResults}
        />

        {error ? <p className="error-banner">{error}</p> : null}

        {isLoading ? (
          <div ref={loadingRef}>
            <LoadingState />
          </div>
        ) : null}

        {hasResults ? (
          <section className="results-layout" ref={resultsRef}>
            <div className="results-main">
              <section className="results-summary-card">
                <div className="section-heading">
                  <p className="eyebrow">Top matches</p>
                  <h2>Best fits for {locationLabel}</h2>
                </div>
                <div className="summary-grid">
                  <div>
                    <span className="summary-label">Best overall pick</span>
                    <strong>{topVenue?.name}</strong>
                  </div>
                  <div>
                    <span className="summary-label">Search type</span>
                    <strong>{result.parsed_query.venue_type}</strong>
                  </div>
                  <div>
                    <span className="summary-label">Mood</span>
                    <strong>{result.parsed_query.vibes.slice(0, 3).join(" · ") || "Open-ended"}</strong>
                  </div>
                </div>
                <div className="summary-actions">
                  <button className="secondary-button" type="button" onClick={handleShareResults}>
                    Share these results
                  </button>
                  {shareStatus ? <p className="share-status">{shareStatus}</p> : null}
                </div>
              </section>

              <div className="venue-list">
                {result.venues.map((venue, index) => (
                  <VenueCard key={venue.id} venue={venue} index={index} />
                ))}
              </div>
            </div>

            <aside className="results-side">
              <NeighborhoodCard neighborhood={result.neighborhood} />
              <MapView venues={result.venues} city={result.parsed_query.city} />

              <section className="trace-card">
                <p className="eyebrow">Behind the scenes</p>
                <h3>The four-agent flow</h3>
                <ul>
                  {result.agent_trace.map((trace) => (
                    <li key={trace.agent}>
                      <strong>{trace.agent}</strong>
                      <span>{trace.summary}</span>
                    </li>
                  ))}
                </ul>
              </section>
            </aside>
          </section>
        ) : (
          <section className="empty-state">
            <p className="eyebrow">Try a city anywhere</p>
            <h2>Search for a place the human way.</h2>
            <p>
              Use the Tokyo placeholder or write your own city and neighborhood, then start the backend to see ranked venues,
              neighborhood notes, and the agent trace.
            </p>
          </section>
        )}
      </main>
    </div>
  );
}
