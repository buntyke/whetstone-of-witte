<script>
  import { onMount } from 'svelte';
  import { page } from '$app/state';
  import { api } from '$lib/api.js';
  import { md, tex } from '$lib/tex.js';

  let data = $state(null);
  let saved = $state({});
  let test = $state({ latex: '', answer_latex: '', answer_kind: 'expr', result: '' });
  const KINDS = ['expr', 'factored', 'numeric', 'equation', 'tuple', 'text', 'self_check'];
  onMount(async () => (data = await api(`/admin/chapters/${page.params.id}`)));

  async function saveEx(e) {
    await api(`/admin/exercises/${e.id}`, { prompt_md: e.prompt_md, answer_latex: e.answer_latex, answer_kind: e.answer_kind, is_core: e.is_core, difficulty: +e.difficulty }, 'PUT');
    saved['e' + e.id] = true;
  }
  async function saveT(t) {
    await api(`/admin/theory/${t.id}`, { title: t.title, body_md: t.body_md }, 'PUT');
    saved['t' + t.id] = true;
  }
  async function runTest() {
    const r = await api('/admin/test-check', test);
    test.result = r.verdict;
  }
</script>

<main class="sheet" style="max-width:1100px">
  {#if data}
    <div class="head"><div class="book"><a href="/admin">Admin</a></div><h1>{data.chapter.numeral}. {data.chapter.title}</h1>
      <div class="sub">Book pages {data.chapter.page_from}–{data.chapter.page_to}</div></div>

    <h3 class="kind" style="margin:10px 0">Test the checker</h3>
    <div class="row" style="margin:0 0 24px;flex-wrap:nowrap">
      <input placeholder="your answer" bind:value={test.latex} />
      <input placeholder="book answer" bind:value={test.answer_latex} />
      <select bind:value={test.answer_kind} style="width:140px">{#each KINDS as k}<option>{k}</option>{/each}</select>
      <button onclick={runTest}>Test</button><b>{test.result}</b>
    </div>

    <h3 class="kind" style="margin:10px 0">Theory items</h3>
    {#each data.theory as t}
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;border-bottom:1px solid var(--line);padding:12px 0">
        <div>
          <input bind:value={t.title} oninput={() => (saved['t' + t.id] = false)} />
          <textarea rows="7" bind:value={t.body_md} oninput={() => (saved['t' + t.id] = false)} style="margin-top:6px"></textarea>
          <div class="row" style="margin-top:6px"><button onclick={() => saveT(t)}>Save</button>{#if saved['t' + t.id]}<span class="ref">saved</span>{/if}<span class="ref">{t.kind} · {t.source_ref || ''}</span></div>
        </div>
        <div style="font-size:17px"><b>{t.title || ''}</b>{@html md(t.body_md)}</div>
      </div>
    {/each}

    <h3 class="kind" style="margin:24px 0 10px">Exercises</h3>
    <table>
      <thead><tr><th>Set</th><th>No.</th><th>Prompt</th><th>Answer</th><th>Kind</th><th>Core</th><th>Diff.</th><th></th></tr></thead>
      <tbody>
        {#each data.exercises as e}
          <tr>
            <td class="ref">{e.set_label}</td>
            <td>{e.label}</td>
            <td><input bind:value={e.prompt_md} /><div style="font-size:16px">{@html md(e.prompt_md)}</div></td>
            <td><input bind:value={e.answer_latex} /><div style="font-size:16px">{@html tex(e.answer_latex || '')}</div></td>
            <td><select bind:value={e.answer_kind}>{#each KINDS as k}<option>{k}</option>{/each}</select></td>
            <td><input type="checkbox" bind:checked={e.is_core} style="width:auto" /></td>
            <td><select bind:value={e.difficulty} style="width:60px">{#each [1, 2, 3, 4, 5] as d}<option value={d}>{d}</option>{/each}</select></td>
            <td><button class="quiet" onclick={() => saveEx(e)}>{saved['e' + e.id] ? 'Saved' : 'Save'}</button></td>
          </tr>
        {/each}
      </tbody>
    </table>
  {/if}
</main>
