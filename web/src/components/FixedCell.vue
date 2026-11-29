<script setup lang="ts">
import { computed } from 'vue'
import { boxStyle, type Placed } from '../geometry'
import type { ControlState } from '../protocol'

// A part of the device that takes no binding: it shows its legend. A press on it is a press on empty space. The
// display is the preset cell (`PresetCell`).
const props = defineProps<{ control: ControlState; place: Placed }>()
const style = computed(() => boxStyle(props.place))
</script>

<template>
  <div class="pointer-events-none absolute inset-ring inset-ring-hair" :style>
    <span class="absolute top-1.25 right-2.25 left-2.25 truncate text-legend text-ink-4">{{ control.legend }}</span>
  </div>
</template>
