import { ui } from './state.svelte.js';

export async function api(path, body, method) {
  const r = await fetch('/api' + path, {
    method: method || (body === undefined ? 'GET' : 'POST'),
    headers: { 'content-type': 'application/json' },
    body: body === undefined ? undefined : JSON.stringify(body)
  });
  if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
  const data = await r.json();
  if (data && data.level) ui.setLevel(data.level);
  return data;
}
