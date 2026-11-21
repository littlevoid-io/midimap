<script setup lang="ts">
defineProps<{ small?: boolean }>()
</script>

<template>
  <button class="rounded-sm border border-line bg-panel disabled:opacity-35" :class="small ? 'px-1.5' : 'px-2.5 py-1'">
    <slot />
  </button>
</template>
