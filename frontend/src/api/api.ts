// PUBLIC_ values are compiled into the browser bundle. Keep private credentials in backend/.env.
const API_URL = (import.meta.env.PUBLIC_API_URL ?? '').trim().replace(/\/+$/, '');

export function apiFetch(input: string, init?: RequestInit): Promise<Response> {
  return fetch(API_URL + (input.startsWith('/') ? input : '/' + input), init);
}
