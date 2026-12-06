<script>
  // Engraved-style emblems for each character. Drawn in one ink colour; locked ones are greyed by CSS.
  let { kind = 'scribe', size = 64, two = false } = $props();
</script>

<svg width={size} height={size} viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
  <circle cx="32" cy="32" r="30" stroke-width="1.5" />
  <circle cx="32" cy="32" r="26.5" stroke-width="0.8" />
  {#if two}
    <!-- ladder II: a beaded outer ring and four stars -->
    <circle cx="32" cy="32" r="28.3" stroke-width="1.2" stroke-dasharray="0.1 3.2" />
    {#each [[32, 3.6], [60.4, 32], [32, 60.4], [3.6, 32]] as [x, y]}<circle cx={x} cy={y} r="2.2" fill="currentColor" stroke="none" />{/each}
  {/if}
  {#if kind === 'scribe'}
    <!-- quill over a line of writing -->
    <path d="M44 12 C30 18 24 30 22 44 L26 40 C30 30 36 22 44 12 Z" />
    <path d="M22 44 L20 50" /><path d="M16 50 H46" stroke-width="1.2" /><path d="M30 46 q3 -3 6 0 t6 0" stroke-width="1.2" />
  {:else if kind === 'abacist'}
    <!-- abacus -->
    <rect x="16" y="16" width="32" height="32" rx="1.5" />
    {#each [24, 32, 40] as y}<path d="M16 {y} H48" stroke-width="1" />{/each}
    {#each [[21, 24], [26, 24], [38, 24], [21, 32], [33, 32], [38, 32], [43, 32], [26, 40], [31, 40], [43, 40]] as [x, y]}<circle cx={x} cy={y} r="2.4" fill="currentColor" stroke="none" />{/each}
  {:else if kind === 'surveyor'}
    <!-- dividers -->
    <circle cx="32" cy="15" r="3" /><path d="M30.5 17.5 L20 50 M33.5 17.5 L44 50" /><path d="M24 38 Q32 42 40 38" stroke-width="1.2" />
  {:else if kind === 'geometer'}
    <!-- triangle with inscribed circle -->
    <path d="M32 13 L51 47 H13 Z" /><circle cx="32" cy="35.5" r="8.5" stroke-width="1.2" /><path d="M32 13 V47" stroke-width="0.9" stroke-dasharray="2 2" />
  {:else if kind === 'alchemist'}
    <!-- flask -->
    <path d="M27 13 H37 M28.5 13 V26 L17 47 Q16 50 19.5 50 H44.5 Q48 50 47 47 L35.5 26 V13" />
    <path d="M21.5 40 H42.5" stroke-width="1.2" /><circle cx="28" cy="45" r="1.4" fill="currentColor" stroke="none" /><circle cx="35" cy="43" r="1" fill="currentColor" stroke="none" />
  {:else if kind === 'astronomer'}
    <!-- telescope and star -->
    <path d="M14 38 L40 22 L43 27 L17 43 Z" /><path d="M28 34 L22 50 M28 34 L36 50" stroke-width="1.5" />
    <path d="M47 11 l1.6 3.6 3.9 .4 -3 2.6 .9 3.8 -3.4 -2 -3.4 2 .9 -3.8 -3 -2.6 3.9 -.4 Z" fill="currentColor" stroke="none" />
  {:else if kind === 'navigator'}
    <!-- compass rose -->
    <circle cx="32" cy="32" r="16" stroke-width="1.2" />
    <path d="M32 12 L36 32 L32 52 L28 32 Z" /><path d="M32 12 L36 32 L28 32 Z" fill="currentColor" stroke="none" />
    <path d="M12 32 L32 29 L52 32 L32 35 Z" stroke-width="1.3" /><circle cx="32" cy="32" r="1.8" fill="currentColor" stroke="none" />
  {:else if kind === 'mage'}
    <!-- wizard hat with stars -->
    <path d="M18 46 H46 M22 46 L34 12 L42 46" /><path d="M34 12 Q40 14 44 20" stroke-width="1.4" />
    <path d="M30 32 l1.2 2.6 2.8 .3 -2.1 1.9 .6 2.8 -2.5 -1.4 -2.5 1.4 .6 -2.8 -2.1 -1.9 2.8 -.3 Z" fill="currentColor" stroke="none" />
    <circle cx="35" cy="24" r="1.2" fill="currentColor" stroke="none" /><circle cx="37" cy="40" r="1.2" fill="currentColor" stroke="none" />
  {:else if kind === 'wrangler'}
    <!-- laurel wreath around a mortarboard -->
    <path d="M20 48 Q12 36 18 20 M44 48 Q52 36 46 20" />
    {#each [24, 31, 38, 44] as y, i}<path d="M{17 + i * 0.3} {y} q-4 -2 -3 -6 M{47 - i * 0.3} {y} q4 -2 3 -6" stroke-width="1.3" />{/each}
    <path d="M22 28 L32 23 L42 28 L32 33 Z" /><path d="M26 30 V36 Q32 39 38 36 V30" /><path d="M42 28 V35" stroke-width="1.2" />
  {:else}
    <!-- sage: open book and lamp flame -->
    <path d="M14 42 Q23 37 32 42 Q41 37 50 42 V24 Q41 19 32 24 Q23 19 14 24 Z" /><path d="M32 24 V42" />
    <path d="M32 9 Q36 14 32 18 Q28 14 32 9 Z" fill="currentColor" stroke="none" />
  {/if}
</svg>
