<script>
  // Saved skill cards as a table: skill, chapter, book. Click a row to read the card.
  import { onMount } from 'svelte';
  import { api } from './api.js';
  import { md } from './tex.js';
  import Widget from './Widget.svelte';
  let { compact = false } = $props();
  let q = $state('');
  let rows = $state([]);
  let open = $state(null);
  let loaded = $state(false);
  let t;
  async function load() { rows = await api('/skills?q=' + encodeURIComponent(q)); loaded = true; }
  onMount(load);
  function search() { clearTimeout(t); t = setTimeout(load, 200); }
</script>

<div class="skills" class:compact>
  <input placeholder="Search your skills" bind:value={q} oninput={search} />
  {#if rows.length}
    <ul class="chapters sk">
      <li class="hd"><span class="nm">Skill</span><span class="ch">Chapter</span><span class="bk">Book</span></li>
      {#each rows as r (r.id)}
        <li class:open={open === r.id}>
          <button class="nm" onclick={() => (open = open === r.id ? null : r.id)}>
            {r.skill}
          </button>
          <span class="ch">{r.numeral}. {r.chapter_title}</span>
          <span class="bk" title={r.book_title}>{r.acronym || ''}</span>
        </li>
        {#if open === r.id}
          <li class="card">
            {#if r.title}<h3>{r.title}</h3>{/if}
            <div class="body">{@html md(r.modern_md || r.body_md)}</div>
            {#if r.widget}<Widget spec={r.widget} />{/if}
            <div class="ref">{r.source_ref || ''} · <a href="/chapter/{r.chapter_id}">open chapter</a></div>
          </li>
        {/if}
      {/each}
    </ul>
  {:else if loaded}
    <p class="ref">{q ? 'No skill matches.' : 'No skills yet. Use ☆ Bookmark on a theory page to keep a card here.'}</p>
  {/if}
</div>

<style>
  .sk{margin-top:14px}
  .sk li{align-items:baseline}
  .sk .hd{font-variant:small-caps;letter-spacing:.12em;font-size:14px;color:var(--muted);padding:4px 0}
  .sk .nm{flex:1;text-align:left;border:0;padding:0;font-size:inherit;background:none;cursor:pointer}
  .sk .hd .nm{cursor:default}
  .sk button.nm:hover{text-decoration:underline}
  .sk li.open button.nm{font-weight:600}
  .sk .nm i{font-size:14px;color:var(--muted);margin-left:6px}
  .sk .ch{flex:1.2;font-size:15px;color:var(--ink2)}
  .sk .bk{width:56px;text-align:right;font-size:15px;color:var(--ink2);font-variant:small-caps;letter-spacing:.06em}
  .sk .card{display:block;padding:12px 4px 16px;border-bottom:1px solid var(--line)}
  .card h3{font-size:21px;font-weight:500;margin:0 0 8px}
  .body :global(p){margin:0 0 10px}
  .body :global(ul){margin:0 0 10px 22px}
  .sk .card :global(li){display:list-item;border:0;padding:2px 0}
  .compact input{font-size:15px;padding:7px 10px}
  .compact .sk{font-size:16px}
</style>
