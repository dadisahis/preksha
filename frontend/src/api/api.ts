const API_URL = import.meta.env.PUBLIC_API_URL || '';

export function apiFetch(
  input: string,
  init?: RequestInit,
): Promise<Response> {
  return fetch(`${API_URL}${input}`, init);
}