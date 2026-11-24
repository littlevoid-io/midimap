<script setup lang="ts">
import { computed } from 'vue'
import { curveTone } from '../curves'
import type { ControlState } from '../protocol'
import { performing } from '../state/mode'
import { recurve } from '../state/panel'
import CurveIcon from './CurveIcon.vue'
import CurveMenu from './CurveMenu.vue'

// The curve of the binding of `control`, drawn with the function the value math uses: accented when it is not linear,
// muted while linear. A click opens the curve picker (`CurveMenu`). In `perform`, and for an auto row (the map holds
// no curve for it), it only shows: no press, no hover, the cell below takes the pointer. On a coarse pointer its hit
// area grows by 6 px on every side. Attributes (size) go to the button, or to the icon box when it only shows.
const props = defineProps<{ control: ControlState }>()
const fixed = computed(() => performing.value || props.control.auto)
</script>

<template>
  <span v-if="fixed" class="grid place-items-center">
    <CurveIcon :curve="control.curve" class="size-4" :class="curveTone(control.curve, true)" />
  </span>
  <CurveMenu
    v-else
    :label="`Curve of ${control.label}`"
    :curve="control.curve"
    muted
    class="pointer-events-auto relative pointer-coarse:after:absolute pointer-coarse:after:-inset-1.5"
    @pick="recurve({ kind: 'control', name: control.control }, $event)"
  />
</template>
