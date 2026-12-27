"use client";

import { useCallback, useEffect, useState } from "react";

import { api } from "./api";

/** Loads the data for a screen, and loads it again when the path changes.
 *
 * const { data, error, loading, reload } = useApi("/risks");
 *
 * Give it null instead of a path to load nothing.
 */
export function useApi(path) {
  const [result, setResult] = useState({});
  const [round, setRound] = useState(0);
  const reload = useCallback(() => setRound((n) => n + 1), []);

  useEffect(() => {
    if (!path) return;
    let wanted = true;
    api(path).then(
      (data) => wanted && setResult({ path, data }),
      (error) => wanted && setResult({ path, error }),
    );
    return () => {
      wanted = false;
    };
  }, [path, round]);

  // After the path changes, the old result belongs to another page or project. Don't show it.
  const { data, error } = result.path === path ? result : {};
  return { data, error, loading: Boolean(path) && !data && !error, reload };
}
