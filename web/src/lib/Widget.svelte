<script>
  import Substitute from './Substitute.svelte';
  import NumberLine from './NumberLine.svelte';
  let { spec } = $props();
</script>

{#if spec?.type === 'substitute'}<Substitute {spec} />{:else if spec?.type === 'numberline'}<NumberLine {spec} />{/if}
