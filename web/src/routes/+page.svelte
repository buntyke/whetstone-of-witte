<script>
  import { onMount } from 'svelte';
  import { api } from '$lib/api.js';
  import Lock from '$lib/Lock.svelte';
  let data = $state(null);
  onMount(async () => (data = await api('/home')));
</script>

<main class="sheet">
  {#if data && data.book}
    <div class="head">
      <h1>Study</h1>
      <div class="sub">{data.book.title}</div>
    </div>
    {#if data.chapters.length}
      <ul class="chapters">
        {#each data.chapters as c}
          <li class:locked={!c.unlocked}>
            <span class="num">{c.numeral}.</span>
            {#if c.unlocked}
              <a href="/chapter/{c.id}">{c.title}</a>
              <span class="count">{c.complete ? 'Complete · ' : ''}{c.ex_done} / {c.ex_total} solved</span>
            {:else}
              <span class="t">{c.title}</span>
              <span class="count"><Lock /> Locked</span>
            {/if}
          </li>
        {/each}
      </ul>
    {:else}
      <p class="empty">No chapters published yet. Publish one in <a href="/admin">admin</a>.</p>
    {/if}
  {:else if data}
    <p class="empty">No book imported yet. Open <a href="/admin">admin</a> and import the content.</p>
  {/if}
</main>

<style>.t{flex:1}</style>
