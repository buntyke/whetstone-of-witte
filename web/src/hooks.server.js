// Forward /api/* to the FastAPI container, so the browser talks to one origin.
const API = process.env.API_URL || 'http://localhost:8000';

export async function handle({ event, resolve }) {
  if (event.url.pathname.startsWith('/api/')) {
    const r = event.request;
    const body = ['GET', 'HEAD'].includes(r.method) ? undefined : await r.text();
    return fetch(API + event.url.pathname + event.url.search, {
      method: r.method,
      headers: { 'content-type': r.headers.get('content-type') || 'application/json' },
      body
    });
  }
  return resolve(event);
}
