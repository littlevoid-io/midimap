<script setup lang="ts">
import { computed } from 'vue'
import { boxStyle, type Placed } from '../geometry'
import type { ControlState } from '../protocol'
import { snapshot } from '../state/map'

// A part of the device that takes no binding. The display shows the page, like the screen of the device; another part
// shows its legend. A press on it is a press on empty space.
const props = defineProps<{ control: ControlState; place: Placed }>()
const style = computed(() => boxStyle(props.place))
</script>

<template>
  <div
    class="pointer-events-none absolute inset-ring"
    :class="control.kind === 'display' ? 'inset-ring-hair-2' : 'inset-ring-hair'"
    :style
  >
    <span v-if="control.kind === 'display' && snapshot" class="absolute bottom-1.5 left-2.25 text-value text-ink-3">
      <b class="mr-0.75 text-2xl/6 font-normal text-ink-1">{{ snapshot.page }}</b>
      of {{ snapshot.pages }}
    </span>
    <span v-else class="absolute top-1.75 left-2.25 text-legend text-ink-4">{{ control.legend }}</span>
  </div>
</template>
