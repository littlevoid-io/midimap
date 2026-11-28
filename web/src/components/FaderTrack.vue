<script setup lang="ts">
import { computed, useTemplateRef } from 'vue'
import { pulses, type Light } from '../lights'
import { spanStyle, type Pickup } from '../pickup'
import { usePulse } from '../pulse'

// The track of a fader: a bar from the origin (the bottom, or zero of a range across it, with a tick there), segments
// stacked from the bottom, or a switch (full when on). A bound track shows a mark at its origin at every value. Over it
// the pickup indicator (`pickup`): a line at the physical position, the travel left outlined. On top the virtual knob
// (`knob`, null: none): the outline of a fader knob at the position of the parameter, which a drive moves, filled with
// the cell so that it hides the ends below; it shows while the pointer would drive the fader (`--hover`). The physical
// line stays above it. `data-track`: the track whose height a drag in `perform` travels (`FaderDrive`).
const props = defineProps<{ light: Light; pickup: Pickup | null; knob: number | null }>()

// The turn of each segment in the pulse after a move of the window of a menu (`pulses`).
const turns = computed(() => (props.light.shape === 'segments' ? pulses(props.light.segments, props.light.shift) : []))
usePulse(useTemplateRef<HTMLElement>('stack'), () =>
  props.light.shape === 'segments' ? (props.light.shift?.count ?? 0) : 0,
)
const bar = computed(() => {
  const light = props.light
  if (light.shape === 'switch') return { from: 0, to: light.on ? 1 : 0, origin: null }
  return light.shape === 'continuous' ? light : null
})
const fill = computed(() => {
  if (!bar.value || bar.value.to === bar.value.from) return null
  return spanStyle(bar.value.from, bar.value.to)
})
</script>

<template>
  <span v-if="light.shape === 'segments'" ref="stack" class="track segments" data-track>
    <i
      v-for="(segment, index) in light.segments"
      :key="index"
      :class="{
        'lit glow': segment.lit,
        faded: segment.faded === 1,
        fainter: segment.faded === 2,
        pulse: turns[index],
      }"
      :style="{ '--turn': turns[index] ?? undefined }"
    />
  </span>
  <span v-else class="track bar" data-track>
    <i v-if="bar?.origin != null" class="tick" :style="{ bottom: `${bar.origin * 100}%` }" />
    <i v-if="bar" class="mark" :style="{ bottom: `calc(${bar.from * 100}% - ${bar.from * 3}px)` }" />
    <i v-if="fill" class="fill glow" :style="fill" />
  </span>
  <span v-if="pickup" class="track">
    <i v-if="pickup.travel" class="travel" :style="spanStyle(...pickup.travel)" />
    <i class="physical" :style="{ bottom: `calc(${pickup.at * 100}% - 1px)` }" />
  </span>
  <span v-if="knob !== null" class="track">
    <i class="knob" :style="{ bottom: `calc(${knob * 100}% - 4.5px)` }" />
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
/* Where the window of a menu cuts items off: more muted towards the end. */
.faded {
  opacity: 0.6;
}
.fainter {
  opacity: 0.3;
}
/* The travel left until pickup: an outline without fill, around the track. */
.travel {
  position: absolute;
  left: 0;
  right: 0;
  border-radius: 4px;
  outline: 1px solid var(--lit);
  outline-offset: 2px;
}
.physical {
  position: absolute;
  z-index: 1;
  left: -5px;
  right: -5px;
  height: 2px;
  border-radius: 1px;
  background: var(--color-ink-1);
}
/* Wider than the physical line, which it frames once picked up. */
.knob {
  position: absolute;
  left: -7px;
  right: -7px;
  height: 9px;
  border: 1.5px solid var(--lit);
  border-radius: 3px;
  background: var(--color-card);
  opacity: var(--hover);
}
</style>
