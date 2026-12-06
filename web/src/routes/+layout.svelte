<script>
  import 'katex/dist/katex.min.css';
  import '../app.css';
  import { ui } from '$lib/state.svelte.js';
  import Emblem from '$lib/Emblem.svelte';
  import { page } from '$app/state';
  const tabs = [['/', 'Study'], ['/books', 'Books'], ['/skills', 'Skills'], ['/levels', 'Levels'], ['/about', 'About']];
  const on = (href) => (href === '/' ? page.url.pathname === '/' || page.url.pathname.startsWith('/chapter') : page.url.pathname.startsWith(href));
  import { onMount } from 'svelte';
  import { api } from '$lib/api.js';
  let { children } = $props();
  onMount(() => { if (!ui.level) api('/levels'); });
</script>

<header class="top">
  <nav class="nav"><a class="brand" href="/">Whetstone of Witte</a>{#each tabs as [href, label]}<a {href} class:on={on(href)} aria-current={on(href) ? 'page' : undefined}>{label}</a>{/each}</nav>
  {#if ui.level}
    <a class="lvl" href="/levels" title="{ui.level.next - ui.level.points} marks to level {ui.level.level + 1}">
      <Emblem kind={ui.level.tier} two={ui.level.ladder === 2} size={30} /><span class="lab">Level</span><b>{ui.level.level}</b>
      <i>{ui.level.title}</i>
      <span class="xp"><i style="width:{(ui.level.progress * 100).toFixed(1)}%"></i></span>
      <span>{ui.level.points.toLocaleString('en-GB')} marks</span>
    </a>
  {/if}
</header>

{#if ui.levelUp}
  <div class="levelup">Level <b>{ui.levelUp.level}</b> · {ui.levelUp.title}</div>
{/if}

{@render children()}
