<script setup lang="ts">
import { computed } from 'vue'
import { arcsOf } from '../arcs'
import type { Light } from '../lights'

// The ring of an encoder: the track and the unlit segments, the mark at the origin, the lit arcs with the glow.
// The `<svg>` is the root: Vue makes an `<svg>` a block only where it is no item of a `v-for` over a constant list.
// There, paths added on a later update were created in the HTML namespace and drew nothing.
const props = defineProps<{ light: Light }>()
const arcs = computed(() => arcsOf(props.light))
// Butt ends keep the gaps between segments; a continuous light has round ends.
const cap = computed(() => (props.light.shape === 'segments' ? 'butt' : 'round'))
</script>

<template>
  <svg viewBox="0 0 22 22" class="arc">
    <path
      v-for="(arc, index) in arcs.track"
      :key="index"
      :d="arc.path"
      class="track"
      :class="{ faded: arc.faded }"
      :stroke-linecap="cap"
    />
    <path v-if="arcs.mark" :d="arcs.mark.path" class="mark" />
    <g class="glow-svg">
      <path
        v-for="(arc, index) in arcs.lit"
        :key="index"
        :d="arc.path"
        class="lit"
        :class="{ faded: arc.faded }"
        :stroke-linecap="cap"
      />
    </g>
  </svg>
</template>

<style scoped>
/* The parent places the ring. */
.arc {
  width: 26px;
  height: 26px;
  overflow: visible;
  fill: none;
  stroke-width: 2.5;
}
/* Unbound: neutral; bound: tinted with its color. */
.track {
  stroke: var(--faint, var(--color-off));
}
.mark {
  stroke: var(--mark);
}
.lit {
  stroke: var(--lit);
}
.faded {
  opacity: 0.35;
}
</style>
