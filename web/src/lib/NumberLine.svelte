<script>
  // Signed terms as steps along a number line: + goes right, − goes left. The stopping point is the sum.
  import { onDestroy } from 'svelte';
  let { spec } = $props();
  const terms = spec.terms;
  const u = spec.unit || '';
  const pos = [0];
  for (const t of terms) pos.push(pos[pos.length - 1] + t);
  const lo = Math.min(...pos) - 1, hi = Math.max(...pos) + 1;
  const W = 600, pad = 24, y = 70;
  const X = (v) => pad + ((v - lo) / (hi - lo)) * (W - 2 * pad);
  let step = $state(0);
  let timer;
  const term = (t, i) => (i === 0 ? (t < 0 ? '-' : '') : t < 0 ? ' - ' : ' + ') + (Math.abs(t) === 1 && u ? '' : Math.abs(t)) + u;
  function play() {
    clearInterval(timer);
    step = 0;
    timer = setInterval(() => { if (step < terms.length) step++; else clearInterval(timer); }, 900);
  }
  onDestroy(() => clearInterval(timer));
  const ticks = Array.from({ length: hi - lo + 1 }, (_, i) => lo + i);
</script>

<figure class="widget">
  <div class="expr">
    {#each terms as t, i}<span class:on={i < step}>{term(t, i)}</span>{/each}
    <span> = </span><b>{step === terms.length ? (pos[step] === 0 ? '0' : (Math.abs(pos[step]) === 1 && u ? (pos[step] < 0 ? '-' : '') : pos[step]) + u) : '?'}</b>
  </div>
  <svg viewBox="0 0 {W} 110" width="100%">
    <line x1={pad} x2={W - pad} y1={y} y2={y} stroke="var(--ink2)" stroke-width="1.5" />
    {#each ticks as t}
      <line x1={X(t)} x2={X(t)} y1={y - 5} y2={y + 5} stroke="var(--ink2)" stroke-width={t === 0 ? 2.5 : 1} />
      {#if t === 0 || t === lo + 1 || t === hi - 1 || t % 5 === 0}<text x={X(t)} y={y + 22} text-anchor="middle" font-size="14" fill="var(--ink2)">{t}{t && u ? u : ''}</text>{/if}
    {/each}
    {#each terms.slice(0, step) as t, i}
      {@const a = X(pos[i])}
      {@const b = X(pos[i + 1])}
      {@const h = 18 + (i % 2) * 14}
      <path d="M{a} {y} Q{(a + b) / 2} {y - h * 2} {b} {y}" fill="none" stroke={t < 0 ? 'var(--red)' : 'var(--ink)'} stroke-width="2" class="arc" />
      <text x={(a + b) / 2} y={y - h - 4} text-anchor="middle" font-size="14" fill={t < 0 ? 'var(--red)' : 'var(--ink)'}>{t > 0 ? '+' : '−'}{Math.abs(t)}{u}</text>
    {/each}
    <circle cx={X(pos[step])} cy={y} r="6" fill="var(--red)" style="transition:cx .5s ease" />
  </svg>
  <div class="row" style="margin-top:4px"><button onclick={play}>{step ? 'Replay' : 'Play'}</button></div>
  {#if spec.caption}<figcaption>{spec.caption}</figcaption>{/if}
</figure>

<style>
  .widget{background:var(--lead);padding:14px 18px;margin:14px 0}
  .expr{font-size:20px;font-family:"IBM Plex Mono",monospace}
  .expr span{color:var(--muted)} .expr span.on{color:var(--ink)}
  .arc{stroke-dasharray:400;stroke-dashoffset:400;animation:draw .6s ease forwards}
  @keyframes draw{to{stroke-dashoffset:0}}
  figcaption{font-size:15px;font-style:italic;color:var(--ink2);margin-top:6px}
  button{font-size:16px;padding:4px 14px}
</style>
