<script>
  import { onMount } from 'svelte';
  import { api } from '$lib/api.js';
  import Emblem from '$lib/Emblem.svelte';
  import Lock from '$lib/Lock.svelte';
  let data = $state(null);
  onMount(async () => (data = await api('/levels')));
  const fmt = (n) => n.toLocaleString('en-GB');
</script>

<main class="sheet">
  <div class="head">
    <h1>Levels</h1>
  </div>

  {#if data}
    {#each data.tiers as t, i}
      {#if i === 10}
        <div class="ladder" class:closed={!data.ladder2_open}>{#if !data.ladder2_open}<Lock /> {/if}Levels 101–200 open when you finish book 6, Higher Algebra</div>
      {/if}
      {@const reached = data.current.level >= t.from}
      {@const here = reached && (t.to === null || data.current.level <= t.to)}
      <section class="tier" class:locked={!reached} class:here>
        <div class="emb"><Emblem kind={t.key} two={t.ladder === 2} size={72} /></div>
        <div class="info">
          <h2>{t.name}</h2>
          <div class="cells">
            {#each t.levels as l}
              {@const done = data.current.level > l.level}
              {@const cur = data.current.level === l.level}
              <div class="cell" class:done class:cur title="{fmt(l.threshold)} marks">
                <span class="n">{l.level}</span>
                {#if cur}
                  <span class="bar"><i style="width:{(data.current.progress * 100).toFixed(1)}%"></i></span>
                {:else if !done}
                  <svg class="lock" viewBox="0 0 12 12" width="11" height="11"><rect x="2" y="5.5" width="8" height="5.5" rx="1" fill="currentColor" /><path d="M4 5.5V4a2 2 0 0 1 4 0v1.5" fill="none" stroke="currentColor" stroke-width="1.3" /></svg>
                {/if}
              </div>
            {/each}
          </div>
        </div>
      </section>
    {/each}
  {/if}
</main>

<style>
  .tier{display:grid;grid-template-columns:96px 1fr;gap:18px;align-items:center;padding:18px 0;border-bottom:1px solid var(--line)}
  .tier:last-child{border-bottom:0}
  .emb{color:var(--ink);display:flex;justify-content:center}
  .tier.here .emb{color:var(--red)}
  .tier.locked .emb{color:#C9C2B3}
  .tier.locked h2,.tier.locked .ref{color:var(--muted)}
  h2{font-size:24px;font-weight:500}
  .tier.here h2::after{content:' · you are here';font-size:15px;font-style:italic;color:var(--red)}
  .cells{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
  .cell{width:76px;height:44px;border:1.5px solid var(--ink2);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;font-size:16px}
  .cell.done{background:var(--ink);color:var(--paper);border-color:var(--ink)}
  .cell.cur{border-color:var(--red);box-shadow:0 0 0 3px rgba(179,38,30,.15)}
  .tier.locked .cell,.cell:not(.done):not(.cur){border-color:#CFC8B9;color:var(--muted)}
  .n{line-height:1;font-weight:700}
  .bar{width:56px;height:4px;background:#D8D2C4}
  .bar i{display:block;height:100%;background:var(--red)}
  .lock{opacity:.6}
  .ladder{margin:26px 0 4px;padding:10px 0;border-top:3px double var(--ink);border-bottom:1px solid var(--line);text-align:center;font-variant:small-caps;letter-spacing:.1em;font-size:15px;color:var(--ink2)}
  .ladder.closed{color:var(--muted)}
  .cells{gap:6px;flex-wrap:nowrap}
  .cell{width:48px;height:42px}
  .bar{width:36px}
  .ladder :global(.lockico){margin-right:6px}
  @media (max-width:600px){.tier{grid-template-columns:64px 1fr}.cells{flex-wrap:wrap}.cell{width:44px}}
</style>
