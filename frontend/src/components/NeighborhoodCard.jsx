export function NeighborhoodCard({ neighborhood }) {
  return (
    <section className="snapshot-card">
      <div className="snapshot-header">
        <p className="eyebrow">Neighborhood Snapshot</p>
        <h3>
          {neighborhood.neighborhood}, {neighborhood.city}
        </h3>
      </div>
      <p className="snapshot-vibe">{neighborhood.vibe}</p>
      <div className="snapshot-ribbon">
        <span>{neighborhood.neighborhood}</span>
        <span>{neighborhood.city}</span>
      </div>
      <div className="snapshot-grid">
        <div>
          <h4>Known for</h4>
          <ul>
            {neighborhood.known_for.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
        <div>
          <h4>Visit intel</h4>
          <ul>
            {neighborhood.tips.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
      </div>
      {neighborhood.caution ? (
        <p className="snapshot-caution">{neighborhood.caution}</p>
      ) : null}
    </section>
  );
}
