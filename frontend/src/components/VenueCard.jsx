function priceLabel(level) {
  return "$".repeat(level || 1);
}

export function VenueCard({ venue, index }) {
  return (
    <article className="venue-card">
      <div className="venue-topline">
        <span className="venue-rank">#{index + 1}</span>
        <span className="venue-category">{venue.category}</span>
      </div>
      <div className="venue-heading">
        <div>
          <h3>{venue.name}</h3>
          <p className="venue-meta">
            {venue.rating.toFixed(1)} rating · {venue.neighborhood} · {priceLabel(venue.price_level)}
          </p>
        </div>
        {venue.hidden_gem ? <span className="badge">Hidden Gem</span> : null}
      </div>
      <div className="venue-score-row">
        <div className="score-chip">
          <strong>{Math.round(venue.match_score)}</strong>
          <span>vibe score</span>
        </div>
        <p className="venue-address">{venue.address}</p>
      </div>
      <p className="venue-reason">{venue.reason}</p>
      <ul className="detail-row">
        {venue.open_now ? <li>Open now</li> : <li>Check hours</li>}
        <li>{venue.transit_text}</li>
        <li>{venue.distance_text}</li>
      </ul>
      <div className="highlight-list">
        {venue.highlights.map((highlight) => (
          <span className="pill" key={highlight}>
            {highlight}
          </span>
        ))}
      </div>
      <div className="source-row">
        {(venue.source_tags?.length ? venue.source_tags : [venue.source.replace("_", " ")]).map((tag) => (
          <span className="source-pill" key={tag}>
            {tag}
          </span>
        ))}
      </div>
      {venue.caution ? <p className="venue-caution">{venue.caution}</p> : null}
    </article>
  );
}
