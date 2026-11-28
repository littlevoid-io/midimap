<script setup lang="ts">
import { computed } from 'vue'
import type { Light } from '../lights'

// The LED of a button: a switch (toggle solid or dim; pulse, momentary and action hollow until on), dots for steps,
// a bar for a continuous value, a neutral dash without a binding.
const props = defineProps<{ light: Light }>()

const fill = computed(() => {
  if (props.light.shape !== 'continuous') return {}
  const { from, to } = props.light
  return { left: `${Math.min(from, to) * 100}%`, width: `${Math.abs(to - from) * 100}%` }
})
</script>

<template>
  <span v-if="light.shape === 'segments'" class="relative flex gap-0.75">
    <i
      v-for="(segment, index) in light.segments"
      :key="index"
      class="dot"
      :class="{ 'lit glow': segment.lit, faded: segment.faded === 1, fainter: segment.faded === 2 }"
    />
  </span>
  <span
    v-else-if="light.shape === 'switch'"
    class="led"
    :class="[light.hollow ? 'hollow' : 'toggle', { on: light.on, glow: light.on || light.hollow }]"
  />
  <span v-else-if="light.shape === 'continuous'" class="led bar"><i class="fill glow" :style="fill" /></span>
  <span v-else class="led none" />
</template>

<style scoped>
.led {
  position: relative;
  flex: none;
  width: 26px;
  height: 5px;
  border-radius: 2.5px;
}
.none {
  background: rgb(255 255 255 / 0.08);
}
.bar {
  background: var(--color-off);
}
.toggle {
  background: var(--dim);
}
.hollow {
  outline: 1.5px solid var(--lit);
  outline-offset: -1.5px;
}
.on {
  background: var(--lit);
}
.fill {
  position: absolute;
  top: 0;
  bottom: 0;
  min-width: 2px;
  border-radius: 2.5px;
  background: var(--lit);
}
.dot {
  width: 7px;
  height: 5px;
  border-radius: 2px;
  background: var(--dim);
}
.dot.lit {
  background: var(--lit);
}
/* Where the window of a menu cuts items off: more muted towards the end. */
.faded {
  opacity: 0.6;
}
.fainter {
  opacity: 0.3;
}
</style>
