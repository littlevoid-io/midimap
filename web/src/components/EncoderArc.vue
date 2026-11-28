<script setup lang="ts">
import { computed } from 'vue'
import { arcsOf, knobRect, pickupArcs } from '../arcs'
import type { Light } from '../lights'
import type { Pickup } from '../pickup'

// The ring of an encoder: the track and the unlit segments, the mark at the origin, the lit arcs with the glow; over
// them the pickup indicator (`pickup`): a tick at the physical position, the travel left outlined; on top the virtual
// knob (`knob`, null: none): an outlined cap across the ring at the position of the parameter, which a drive moves,
// filled with the cell so that it hides the ends below; it shows while the pointer would drive the encoder (`--hover`).
// The tick stays above it.
// The `<svg>` is the root: Vue makes an `<svg>` a block only where it is no item of a `v-for` over a constant list.
// There, paths added on a later update were created in the HTML namespace and drew nothing.
const props = defineProps<{ light: Light; pickup: Pickup | null; knob: number | null }>()
const arcs = computed(() => arcsOf(props.light))
const indicator = computed(() => (props.pickup ? pickupArcs(props.pickup) : null))
// Butt ends keep the gaps between segments; a continuous light has round ends.
const cap = computed(() => (props.light.shape === 'segments' ? 'butt' : 'round'))
// A pulsing segment is made anew at every move of the window: its animation starts again.
const moves = computed(() => (props.light.shape === 'segments' ? (props.light.shift?.count ?? 0) : 0))
</script>

<template>
  <svg viewBox="0 0 22 22" class="arc">
    <path
      v-for="(arc, index) in arcs.track"
      :key="arc.pulse ? `${index}:${moves}` : index"
      :d="arc.path"
      class="track"
      :class="{ faded: arc.faded, pulse: arc.pulse }"
      :style="{ '--turn': arc.pulse ?? undefined }"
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
    <path v-if="indicator?.band" :d="indicator.band" class="band" />
    <rect v-if="knob !== null" v-bind="knobRect(knob)" class="knob" />
    <path v-if="indicator" :d="indicator.tick" class="tick" />
  </svg>
</template>

<style scoped>
/* The parent places and sizes the ring; its lines scale with it. */
.arc {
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
/* After a move of the window of a menu: the segments ahead light up briefly, one after the other. */
.pulse {
  animation: pulse 0.45s ease-out calc((var(--turn) - 1) * 0.08s);
}
@keyframes pulse {
  35% {
    stroke: var(--lit);
    opacity: 0.85;
  }
}
/* The travel left until pickup: an outline without fill, around the ring. */
.band {
  stroke: var(--lit);
  stroke-width: 1;
  stroke-linejoin: round;
}
.tick {
  stroke: var(--color-ink-1);
  stroke-width: 1.5;
  stroke-linecap: round;
}
.knob {
  fill: var(--color-card);
  stroke: var(--lit);
  stroke-width: 1.25;
  stroke-linejoin: round;
  opacity: var(--hover);
}
</style>
