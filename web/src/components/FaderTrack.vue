<script setup lang="ts">
import { computed } from 'vue'
import type { Light } from '../lights'

// The track of a fader: a bar from the origin (the bottom, or zero of a range across it, with a tick there), segments
// stacked from the bottom, or a switch (full when on). A bound track shows a mark at its origin at every value.
const props = defineProps<{ light: Light }>()

const bar = computed(() => {
  const light = props.light
  if (light.shape === 'switch') return { from: 0, to: light.on ? 1 : 0, origin: null }
  return light.shape === 'continuous' ? light : null
})
const fill = computed(() => {
  if (!bar.value || bar.value.to === bar.value.from) return null
  const { from, to } = bar.value
  return { bottom: `${Math.min(from, to) * 100}%`, height: `${Math.abs(to - from) * 100}%` }
})
</script>

<template>
  <span v-if="light.shape === 'segments'" class="track segments">
    <i
      v-for="(segment, index) in light.segments"
      :key="index"
      :class="{ 'lit glow': segment.lit, faded: segment.faded }"
    />
  </span>
  <span v-else class="track bar">
    <i v-if="bar?.origin != null" class="tick" :style="{ bottom: `${bar.origin * 100}%` }" />
    <i v-if="bar" class="mark" :style="{ bottom: `calc(${bar.from * 100}% - ${bar.from * 3}px)` }" />
    <i v-if="fill" class="fill glow" :style="fill" />
  </span>
</template>

<style scoped>
.track {
  position: absolute;
  left: calc(50% - 4px);
  width: 8px;
  top: 52px;
  bottom: 12px;
}
/* Unbound: neutral; bound: tinted with its color. */
.bar {
  border-radius: 4px;
  background: var(--faint, var(--color-off));
}
.fill {
  position: absolute;
  left: 0;
  right: 0;
  min-height: 2px;
  border-radius: 4px;
  background: var(--lit);
}
.mark {
  position: absolute;
  left: 0;
  right: 0;
  height: 3px;
  border-radius: 1.5px;
  background: var(--mark);
}
.tick {
  position: absolute;
  left: -4px;
  right: -4px;
  height: 1px;
  margin-bottom: -0.5px;
  background: var(--color-ink-3);
}
.segments {
  display: flex;
  flex-direction: column-reverse;
  gap: 2px;
}
.segments i {
  flex: 1;
  border-radius: 2px;
  background: var(--faint, var(--color-off));
}
.segments i.lit {
  background: var(--lit);
}
.faded {
  opacity: 0.35;
}
</style>
