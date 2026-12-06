<script>
  // Sliders for the variables; each expression shows its value as a number and a bar.
  import { tex } from './tex.js';
  let { spec } = $props();
  let vals = $state(Object.fromEntries(Object.entries(spec.vars).map(([k, v]) => [k, v.value ?? v.min])));
  const names = Object.keys(spec.vars);
  const fns = spec.exprs.map((e) => {
    try { return new Function(...names, `return (${e.js});`); } catch { return () => NaN; }
  });
  const values = $derived(fns.map((f) => { try { return f(...names.map((n) => vals[n])); } catch { return NaN; } }));
  const max = $derived(Math.max(1, ...values.map((v) => Math.abs(v)).filter(Number.isFinite)));
  const allEqual = $derived(values.length > 1 && values.every((v) => Math.abs(v - values[0]) < 1e-9));
  const fmt = (v) => (Number.isFinite(v) ? (Number.isInteger(v) ? v.toLocaleString('en-GB') : v.toFixed(3)) : '—');
</script>

<figure class="widget">
  {#each names as n}
    <label class="slider">
      <span class="var">{@html tex(n)} = <b>{vals[n]}</b></span>
      <input type="range" min={spec.vars[n].min} max={spec.vars[n].max} step={spec.vars[n].step ?? 1} bind:value={vals[n]} oninput={(e) => (vals[n] = +e.currentTarget.value)} />
    </label>
  {/each}
  <div class="rows">
    {#each spec.exprs as e, i}
      <div class="r">
        <span class="ex">{@html tex(e.tex)}</span>
        <span class="track"><i class:neg={values[i] < 0} style="width:{Math.min(100, (Math.abs(values[i]) / max) * 100)}%"></i></span>
        <span class="v">{fmt(values[i])}</span>
      </div>
    {/each}
  </div>
  {#if allEqual}<div class="eq">Always equal</div>{/if}
  {#if spec.caption}<figcaption>{spec.caption}</figcaption>{/if}
</figure>

<style>
  .widget{background:var(--lead);padding:14px 18px;margin:14px 0}
  .slider{display:grid;grid-template-columns:110px 1fr;align-items:center;gap:12px;font-variant:normal;letter-spacing:0;font-size:18px;color:var(--ink);margin:0 0 6px}
  input[type=range]{accent-color:var(--red);padding:0;border:0;background:transparent}
  .rows{margin-top:8px}
  .r{display:grid;grid-template-columns:110px 1fr 70px;align-items:center;gap:12px;padding:4px 0;font-size:18px}
  .track{height:10px;background:#DCD5C6}
  .track i{display:block;height:100%;background:var(--ink);transition:width .25s ease}
  .track i.neg{background:var(--red)}
  .v{text-align:right;font-variant-numeric:tabular-nums}
  .eq{font-family:Caveat,cursive;color:var(--red);font-size:24px;margin-top:2px}
  figcaption{font-size:15px;font-style:italic;color:var(--ink2);margin-top:6px}
</style>
