<script>
  import { onMount } from 'svelte';
  import { goto } from '$app/navigation';
  import { api } from '$lib/api.js';
  import Lock from '$lib/Lock.svelte';
  let books = $state([]);
  let confirming = $state(null);
  let shown = $state(null);
  async function load() { books = (await api('/books')).books; }
  onMount(load);
  async function resume(b) { await api(`/books/${b.id}/resume`, {}); goto('/'); }
  async function reset(b) { await api(`/books/${b.id}/reset`, {}); confirming = null; await load(); }
  const stop = (f) => (e) => { e.stopPropagation(); f(); };
</script>

<svelte:window onkeydown={(e) => e.key === 'Escape' && (shown = null)} />

<main class="sheet">
  <div class="head"><h1>Books</h1></div>
  <ul class="chapters bk">
    {#each books as b (b.id)}
      <li class:locked={!b.unlocked} onclick={() => (shown = b)} onkeydown={(e) => e.key === 'Enter' && (shown = b)} role="button" tabindex="0">
        <span class="num">{b.seq}.</span>
        <span class="nm">{b.title}</span>
        <span class="by">{b.author}{#if b.year} · {b.year}{/if}</span>
        <span class="act">
          {#if !b.unlocked}
            <span class="count"><Lock /> Locked</span>
          {:else if b.chapters === 0}
            <span class="count">Not added yet</span>
          {:else if confirming === b.id}
            <span class="warn">Erase all progress?</span>
            <button class="danger sm" onclick={stop(() => reset(b))}>Yes</button>
            <button class="quiet sm" onclick={stop(() => (confirming = null))}>No</button>
          {:else}
            <button class="primary sm" onclick={stop(() => resume(b))}>Resume</button>
            <button class="quiet sm" onclick={stop(() => (confirming = b.id))}>Reset</button>
          {/if}
        </span>
      </li>
    {/each}
  </ul>
</main>

{#if shown}
  <div class="veil" onclick={() => (shown = null)} role="presentation">
    <div class="pop sheet" onclick={(e) => e.stopPropagation()} role="dialog" aria-modal="true" aria-label={shown.title}>
      <button class="close quiet" onclick={() => (shown = null)} aria-label="Close">×</button>
      <img src="/covers/{shown.cover}" alt="Title page of {shown.title}" />
      <div>
        <h2>{shown.title}</h2>
        <div class="by2">{shown.author}{#if shown.year} · {shown.year}{/if} · <span class="ac">{shown.acronym}</span></div>
        <p>{shown.blurb}</p>
        {#if shown.source_url}<a href={shown.source_url} target="_blank" rel="noopener">Free copy online</a>{/if}
      </div>
    </div>
  </div>
{/if}

<style>
  .bk li{cursor:pointer;align-items:center}
  .bk li:hover .nm{text-decoration:underline}
  .bk .num{width:36px}
  .nm{flex:1.6}
  .by{flex:1;padding-right:8px;font-size:15px;font-style:italic;color:var(--ink2)}
  .act{width:150px;display:flex;justify-content:flex-end;align-items:center;gap:4px}
  .bk li.locked .nm,.bk li.locked .by{color:var(--muted)}
  button.sm{font-size:15px;padding:4px 12px}
  button.danger{border-color:var(--red);color:var(--red)}
  .warn{font-size:14px;color:var(--red);margin-right:4px}
  .veil{position:fixed;inset:0;background:rgba(40,34,24,.35);display:flex;align-items:center;justify-content:center;z-index:20;padding:20px}
  .pop{position:relative;display:flex;gap:24px;max-width:760px;width:100%;padding:28px 32px;margin:0}
  .pop img{width:150px;height:214px;object-fit:cover;object-position:top;border:1px solid var(--line);flex:none;background:#fff}
  .pop h2{font-size:24px;font-weight:500;margin:0 30px 2px 0}
  .by2{font-style:italic;color:var(--ink2);font-size:16px;margin-bottom:10px}
  .ac{font-style:normal;font-variant:small-caps;letter-spacing:.08em}
  .pop p{font-size:16px;line-height:1.55;margin:0 0 10px}
  .pop a{font-size:15px}
  .close{position:absolute;top:8px;right:10px;font-size:26px;text-decoration:none;padding:0 8px}
  @media (max-width:640px){.by{display:none}.pop{flex-direction:column}.pop img{width:110px;height:157px}}
</style>
