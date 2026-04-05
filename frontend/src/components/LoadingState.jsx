const STEPS = [
  "Reading the vibe in your request",
  "Looking for strong local matches",
  "Checking which picks feel genuinely right",
  "Adding neighborhood context you can actually use",
];

export function LoadingState() {
  return (
    <section className="loading-card">
      <p className="eyebrow">LocalLens agents are working</p>
      <h3>Searching like a local, not a directory.</h3>
      <div className="loading-steps">
        {STEPS.map((step, index) => (
          <div className="loading-step" key={step} style={{ animationDelay: `${index * 0.15}s` }}>
            <span className="loading-dot" />
            <p>{step}</p>
          </div>
        ))}
      </div>
    </section>
  );
}
