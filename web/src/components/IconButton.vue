<script setup lang="ts">
// A button that shows an icon. `label` names it for assistive technology and is its native tooltip: it appears only
// while the pointer rests on the button. Attributes go to the button.
defineProps<{ label: string }>()
</script>

<template>
  <button
    :aria-label="label"
    :title="label"
    class="grid place-items-center rounded-control text-ink-2 hover:bg-white/14 hover:text-ink-1 active:bg-white/20 disabled:opacity-35 disabled:hover:bg-transparent"
  >
    <slot />
  </button>
</template>
