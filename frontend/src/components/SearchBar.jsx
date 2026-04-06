export function SearchBar({ query, onQueryChange, onSubmit, isLoading, backendStatus, hasResults }) {
  function handleKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      event.currentTarget.form?.requestSubmit();
    }
  }

  return (
    <form className="search-shell" onSubmit={onSubmit}>
      <div className="search-intro">
        <label className="search-label" htmlFor="query">
          Describe a place like you would to a very well-connected friend.
        </label>
        <p className="search-kicker">Warm language in. Serious signal out.</p>
      </div>
      <textarea
        id="query"
        className="search-input"
        rows="4"
        placeholder="I'm visiting Tokyo and want a calm, local breakfast spot near Shimokitazawa that feels warm, not touristy, and easy to linger in."
        value={query}
        onChange={(event) => onQueryChange(event.target.value)}
        onKeyDown={handleKeyDown}
      />
      <div className="search-actions">
        <button className="primary-button" type="submit" disabled={isLoading}>
          {isLoading ? "Searching your city..." : hasResults ? "Find a new place" : "Find my place"}
        </button>
        <p className="search-hint">
          No filters, no dropdown maze. Just describe the mood.
        </p>
      </div>
      {backendStatus === "waking" ? (
        <p className="backend-status">Waking up the search engine on Render. First query can take a little longer.</p>
      ) : null}
      <p className="positioning-line">Google Maps ranks by reviews. LocalLens ranks by your vibe.</p>
    </form>
  );
}
