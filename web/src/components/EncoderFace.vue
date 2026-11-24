<script setup lang="ts">
import { LINE_TONES, NAME, type Line } from '../cells'
import { indicated } from '../indicator'
import type { Light } from '../lights'
import { knobOf, pickupOf } from '../pickup'
import type { ControlState } from '../protocol'
import { positions } from '../state/positions'
import EncoderArc from './EncoderArc.vue'

// An encoder: label, value line, name, ring with the pickup indicator and the virtual knob.
defineProps<{ control: ControlState; line: Line; light: Light }>()
</script>

<template>
  <span
    class="absolute top-1.25 left-2.25 truncate text-label font-medium"
    :class="control.pinned ? 'right-6' : 'right-2.25'"
  >
    {{ control.label }}
  </span>
  <span
    class="value absolute bottom-1.75 left-2.25 flex items-baseline justify-between gap-1"
    :class="{ curved: indicated(control) }"
  >
    <span class="truncate text-value" :class="LINE_TONES[line.tone]">{{ line.text }}</span>
    <span :class="NAME">{{ control.control }}</span>
  </span>
  <EncoderArc
    class="dial absolute right-1.5"
    :light
    :pickup="pickupOf(control, positions)"
    :knob="knobOf(control)"
    data-arc
  />
</template>

<style scoped>
/* The ring sits right of the value line at 26 px. In a cell that fits it at that size or larger above the value line,
   below the label line (`face` container, `ControlCell.css`: 38 x 78 px and up), it moves there and grows: 6 px
   from the right edge (as many at least on the left), 4 px from the label line (ends 21 px from the top) and the
   value line (begins 23 px from the bottom). */
.value {
  right: 36px;
}
/* TEMPORARY (Q19, option A): the curve of the cell (`CellCurve`, 22 px) ends the value line. */
.value.curved {
  right: 58px;
}
.dial {
  --dial: 26px;
  bottom: 5px;
  width: var(--dial);
  height: var(--dial);
}
@container face (min-width: 38px) and (min-height: 78px) {
  .value {
    right: 9px;
  }
  .value.curved {
    right: 28px;
  }
  .dial {
    --dial: min(100cqw - 12px, 100cqh - 52px);
    bottom: 27px;
  }
}
</style>
