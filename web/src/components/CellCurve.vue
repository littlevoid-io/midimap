<script setup lang="ts">
import { computed } from 'vue'
import { boxStyle, type Placed } from '../geometry'
import type { ControlState } from '../protocol'
import CurveIndicator from './CurveIndicator.vue'

// The curve of a bound encoder or fader in the bottom right corner of its cell, while the cell is wide enough
// (`curveInCell`); a narrower one shows it on the tab of the control (`ControlPart`). A layer over the cell at its
// `place`, not inside it: the cell is a button, and a button holds no button. The layer takes no pointer: presses
// beside the curve reach the cell, and drops see through it (`zoneAt`). The encoder face leaves room on its value
// line (`curved`, `EncoderFace`).
const props = defineProps<{ control: ControlState; place: Placed }>()
const style = computed(() => boxStyle(props.place))
</script>

<template>
  <div class="spot pointer-events-none absolute z-1" :class="control.kind" :style>
    <span class="corner absolute flex"><CurveIndicator :control class="size-5.5" /></span>
  </div>
</template>

<style scoped>
/* The same container as the face of the cell (`ControlCell.css`): an encoder places its ring by the size of the cell. */
.spot {
  container: spot / size;
}
/* 4 px from the edges: the radius of the hover (6 px) nests in the cell corner (10 px). */
.corner {
  right: 4px;
  bottom: 4px;
}
/* The ring of a small encoder takes the bottom right (26 px, 6 px from the edge): the curve goes left of it. */
.encoder .corner {
  right: 34px;
}
@container spot (min-width: 38px) and (min-height: 78px) {
  .encoder .corner {
    right: 4px;
  }
}
</style>
