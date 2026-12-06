<script>
  import { onMount, tick } from 'svelte';
  import { page } from '$app/state';
  import { api } from '$lib/api.js';
  import { md, tex } from '$lib/tex.js';
  import Widget from '$lib/Widget.svelte';
  import SkillCards from '$lib/SkillCards.svelte';

  let data = $state(null);
  let mode = $state('theory');      // theory | exercises
  let ti = $state(0);               // theory index
  let si = $state(0);               // set index
  let ei = $state(0);               // exercise index within set
  let answer = $state('');
  let fb = $state(null);            // {cls, text, key}
  let float = $state(null);
  let started = Date.now();
  let input;
  let locked = $state(false);
  let bookWording = $state(typeof localStorage !== 'undefined' && localStorage.getItem('bookWording') === '1');
  $effect(() => { try { localStorage.setItem('bookWording', bookWording ? '1' : '0'); } catch {} });

  const theory = $derived(data ? data.theory : []);
  const sets = $derived(data ? data.sets : []);
  const set = $derived(sets[si]);
  const ex = $derived(set ? set.exercises[ei] : null);
  const done = (e) => e.state === 'solved' || e.state === 'revealed';
  const allEx = $derived(sets.flatMap((s, a) => s.exercises.map((e, b) => ({ e, a, b }))));
  const solvedCount = $derived(allEx.filter((x) => done(x.e)).length);

  onMount(async () => {
    try { data = await api(`/chapters/${page.params.id}`); } catch (e) { locked = true; return; }
    const want = page.url.searchParams.get('t');
    if (want !== null && theory[+want]) { mode = 'theory'; ti = +want; return; }
    const t = theory.findIndex((x) => !x.acked);
    if (t >= 0 || !allEx.length) { mode = 'theory'; ti = Math.max(t, 0); }
    else goFirstOpen();
  });

  function goFirstOpen() {
    mode = 'exercises';
    const open = allEx.find((x) => !done(x.e)) || allEx[0];
    if (open) select(open.a, open.b);
  }

  async function select(a, b) {
    si = a; ei = b; answer = ''; fb = null; started = Date.now();
    const e = sets[a].exercises[b];
    if (e.state === 'solved') fb = { cls: 'ok', text: 'Solved.', key: e.answer_latex };
    if (e.state === 'revealed') fb = { cls: 'warn', text: 'Answer shown.', key: e.answer_latex, claim: true };
    await tick();
    input?.focus();
  }

  function next() {
    const i = allEx.findIndex((x) => x.a === si && x.b === ei);
    const after = allEx.slice(i + 1).find((x) => !done(x.e)) || allEx.find((x) => !done(x.e));
    if (after) select(after.a, after.b);
    else fb = { cls: 'ok', text: 'Chapter complete. Every exercise is done.' };
  }

  async function ack() {
    const t = theory[ti];
    if (!t.acked) {
      await api(`/theory/${t.id}/ack`, {});
      t.acked = true;
    }
    if (ti < theory.length - 1) ti++;
    else goFirstOpen();
  }

  async function toggleSkill() {
    const t = theory[ti];
    await api(`/theory/${t.id}/skill`, { on: !t.saved });
    t.saved = !t.saved;
  }

  function pop(n) {
    if (!n) return;
    float = '+' + n;
    setTimeout(() => (float = null), 1400);
  }

  async function check() {
    if (!ex) return;
    if (done(ex)) return next();
    const r = await api(`/exercises/${ex.id}/check`, {
      latex: answer,
      time_spent_s: Math.min(1800, Math.round((Date.now() - started) / 1000))
    });
    started = Date.now();
    if (r.verdict === 'correct') {
      ex.state = 'solved';
      ex.answer_latex = r.answer_latex;
      fb = { cls: 'ok', text: r.gained ? `Correct. +${r.gained} marks.` : 'Correct.', key: r.answer_latex };
      pop(r.gained);
    } else if (r.verdict === 'wrong') {
      ex.attempts += 1;
      fb = { cls: 'bad', text: r.message + ' Try again.' };
    } else {
      fb = { cls: 'warn', text: r.message };
    }
  }

  async function reveal() {
    const r = await api(`/exercises/${ex.id}/reveal`, {});
    ex.state = 'revealed';
    ex.answer_latex = r.answer_latex;
    fb = { cls: 'warn', text: 'The book gives:', key: r.answer_latex, claim: true };
  }

  async function claim() {
    const r = await api(`/exercises/${ex.id}/claim`, {});
    ex.state = 'solved';
    fb = { cls: 'ok', text: `Marked as solved. +${r.gained} marks.`, key: ex.answer_latex };
    pop(r.gained);
  }

  async function markDone() {
    const r = await api(`/exercises/${ex.id}/done`, {});
    ex.state = 'solved';
    fb = { cls: 'ok', text: r.gained ? `Done. +${r.gained} marks.` : 'Done.' };
    pop(r.gained);
  }

  function keys(e) {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); check(); }
  }
</script>

<main class="sheet">
  {#if locked}
    <p class="empty">This chapter is locked. Finish the chapter before it to open it. <a href="/">Back to Study</a></p>
  {:else if data}
    <div class="head">
      <h1>{data.chapter.numeral}. {data.chapter.title}</h1>
    </div>

    <nav class="tabs">
      <button class:on={mode === 'theory'} onclick={() => (mode = 'theory')}>Theory</button>
      <button class:on={mode === 'exercises'} onclick={goFirstOpen} disabled={!allEx.length}>Exercises</button>
    </nav>

    {#if mode === 'theory' && theory.length}
      {@const t = theory[ti]}
      <div class="prog">
        <div class="dots">
          {#each theory as x, i}
            <button class="dot" class:solved={x.acked} class:cur={i === ti} title={x.title || 'Item ' + (i + 1)} onclick={() => (ti = i)}></button>
          {/each}
        </div>
        <span>{ti + 1} of {theory.length}</span>
      </div>
      <section class="theory">
        <div class="kind">{t.skill ? 'Skill · ' + t.skill : t.kind}</div>
        {#if t.title}<h2>{t.title}</h2>{/if}
        <div class="body">{@html md(bookWording || !t.modern_md ? t.body_md : t.modern_md)}</div>
        {#if t.widget}<Widget spec={t.widget} />{/if}
        <div class="ref">
          {t.source_ref || ''}
          {#if t.modern_md}· <button class="link" onclick={() => (bookWording = !bookWording)}>{bookWording ? 'Modern wording' : "Book's wording"}</button>{/if}
        </div>
        <div class="row">
          <button class="primary" onclick={ack}>{t.acked ? 'Next' : 'Got it'}</button>
          {#if ti > 0}<button class="quiet" onclick={() => ti--}>Back</button>{/if}
          {#if t.skill}<button class="bookmark" class:on={t.saved} onclick={toggleSkill} title="Keep this card in Skills">{t.saved ? '★ Bookmarked' : '☆ Bookmark'}</button>{/if}
        </div>
      </section>
    {:else if mode === 'exercises' && ex}
      <div class="prog">
        <div class="dots">
          {#each set.exercises as x, b}
            <button class="dot {x.state}" class:bonus={!x.is_core} class:cur={b === ei} title="{x.label}" onclick={() => select(si, b)}></button>
          {/each}
        </div>
        <span>{solvedCount} / {allEx.length} in chapter</span>
      </div>

      {#if sets.length > 1}
        <select class="setpick" value={si} onchange={(e) => select(+e.currentTarget.value, 0)}>
          {#each sets as s, a}<option value={a}>{s.label} · {s.exercises.filter(done).length}/{s.exercises.length}</option>{/each}
        </select>
      {/if}

      <section class="q">
        <div class="qno">{ex.label}.</div>
        {#if ex.state === 'solved'}<div class="mark">✓</div>{/if}
        {#if set.given}<div class="given">{@html md(set.given)}</div>{/if}
        {#if set.instruction}<p class="instr">{@html md(set.instruction)}</p>{/if}
        <div class="prompt">{@html md(ex.prompt_md)}</div>

        {#if !done(ex) && ex.answer_kind === 'self_check'}
          <p class="ref" style="font-size:17px">The book gives no answer to check against. Work it on paper, then mark it done.</p>
        {:else if !done(ex)}
          <label for="ans">Your answer · LaTeX</label>
          <textarea id="ans" class="ans" spellcheck="false" bind:this={input} bind:value={answer} onkeydown={keys}></textarea>
          <div class="preview">
            {#if answer.trim()}{@html tex(answer, true)}{:else}<span class="ph">Your answer appears here</span>{/if}
          </div>
        {/if}

        <div class="row" style="position:relative">
          {#if done(ex)}
            <button class="primary" onclick={next}>Next question<span class="kbd">⏎</span></button>
            {#if fb && fb.claim && ex.state === 'revealed'}<button class="quiet" onclick={claim}>I had it right</button>{/if}
          {:else if ex.answer_kind === 'self_check'}
            <button class="primary" onclick={markDone}>Mark done</button>
            <button class="quiet" onclick={next}>Skip</button>
          {:else}
            <button class="primary" onclick={check}>Check<span class="kbd">⏎</span></button>
            <button class="quiet" onclick={reveal}>Show answer</button>
            <button class="quiet" onclick={next}>Skip</button>
            <span class="tries">{ex.attempts ? `${ex.attempts} wrong ${ex.attempts === 1 ? 'try' : 'tries'}` : 'first try'}</span>
          {/if}
          {#if float}<span class="float">{float}</span>{/if}
        </div>
        {#if fb}
          <div class="fb {fb.cls}">
            {fb.text}
            {#if fb.key}<span class="keyline">Book: {@html tex(fb.key)}</span>{/if}
          </div>
        {/if}
      </section>

      <div class="foot">
        <span>{ex.is_core ? 'Core' : 'Bonus'} · difficulty {ex.difficulty}</span>
        <span>{ex.source_ref || ''}</span>
      </div>
      <details class="skillbox">
        <summary>Skills</summary>
        <SkillCards compact />
      </details>
    {:else}
      <p class="empty">Nothing here yet.</p>
    {/if}
  {/if}
</main>

<svelte:window onkeydown={(e) => { if (e.key === 'Enter' && mode === 'exercises' && ex && done(ex) && !['TEXTAREA','BUTTON','INPUT'].includes(document.activeElement?.tagName)) { e.preventDefault(); next(); } }} />
