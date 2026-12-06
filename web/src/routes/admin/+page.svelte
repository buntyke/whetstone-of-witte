<script>
  import { onMount } from 'svelte';
  import { api } from '$lib/api.js';
  let rows = $state([]);
  let msg = $state('');
  const load = async () => (rows = await api('/admin/chapters'));
  onMount(load);

  async function importAll() {
    msg = 'Importing…';
    const r = await api('/admin/import', {});
    msg = Object.entries(r).map(([k, v]) => `${k}: ${v.chapters} chapters, ${v.theory} theory items, ${v.exercises} exercises`).join('; ');
    load();
  }
  async function toggle(c) {
    await api(`/admin/chapters/${c.id}/publish`, { published: !c.published });
    load();
  }
</script>

<main class="sheet">
  <div class="head"><div class="book">Admin</div><h1>Content</h1></div>
  <div class="row" style="margin:0 0 18px">
    <button onclick={importAll}>Import content folder</button>
    <span class="ref">{msg}</span>
  </div>
  <table>
    <thead><tr><th>Book</th><th>Ch.</th><th>Title</th><th>Theory</th><th>Exercises</th><th>No answer</th><th>Status</th></tr></thead>
    <tbody>
      {#each rows as c}
        <tr>
          <td>{c.book}</td><td>{c.numeral}</td>
          <td><a href="/admin/chapter/{c.id}">{c.title}</a></td>
          <td>{c.theory}</td><td>{c.exercises}</td><td>{c.no_answer || ''}</td>
          <td><button class="quiet" onclick={() => toggle(c)}>{c.published ? 'Published' : 'Draft'}</button></td>
        </tr>
      {/each}
    </tbody>
  </table>
</main>
