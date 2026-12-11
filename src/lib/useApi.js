import { useEffect, useState } from "react";
import { getJSON } from "./api";

// Lists already loaded this session, so reopening a modal doesn't refetch.
const cache = new Map();

/**
 * Load a list from the backend.
 * Pass `enabled = false` to postpone the request (e.g. until a modal opens).
 * Returns { data, loading, error }.
 */
export function useApiList(path, enabled = true) {
  const [state, setState] = useState({ data: [], loading: true, error: null });

  useEffect(() => {
    if (!enabled || cache.has(path)) return;
    let cancelled = false;
    getJSON(path)
      .then((items) => {
        cache.set(path, items);
        if (!cancelled) setState({ data: items, loading: false, error: null });
      })
      .catch((error) => {
        if (!cancelled) setState({ data: [], loading: false, error });
      });
    return () => {
      cancelled = true;
    };
  }, [path, enabled]);

  const cached = cache.get(path);
  return {
    data: cached ?? state.data,
    loading: cached ? false : state.loading,
    error: cached ? null : state.error,
  };
}
