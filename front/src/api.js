export const API_URL = import.meta.env.VITE_API_URL || "http://localhost:5000";

// Wrapper fino sobre fetch: mantém a mesma interface (retorna a Promise do fetch)
export function apiFetch(caminho, opcoes) {
  return fetch(`${API_URL}${caminho}`, opcoes);
}
