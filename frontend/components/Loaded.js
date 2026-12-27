"use client";

/** Shows "Loading…", what went wrong, or the empty text. Otherwise it shows the data.
 *
 * <Loaded result={useApi("/risks")} empty="No risks yet.">{(risks) => ...}</Loaded>
 */
export default function Loaded({ result, empty, children }) {
  if (result.error) {
    return (
      <p role="alert">
        {result.error.message}{" "}
        {result.error.status !== 403 && result.error.status !== 404 && (
          <button className="text-link" onClick={result.reload}>
            Try again
          </button>
        )}
      </p>
    );
  }
  if (result.loading) return <p>Loading…</p>;
  if (!result.data || result.data.length === 0) return <p>{empty}</p>;
  return children(result.data);
}
