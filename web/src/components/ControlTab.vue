<script setup lang="ts">
import { useElementSize } from '@vueuse/core'
import { computed, useTemplateRef, watch } from 'vue'
import { controlPlace, controlTabWidth } from '../state/geometry'
import { selected } from '../state/panel'
import ControlPart from './ControlPart.vue'

// The buttons of the tab of one selected bound control of a group (`ControlPart`), beside the group tab: right of it,
// left where they would pass the right edge of the panel (`controlTab`). Its outline and glass are `ControlOutline`,
// under the group tab. Outside a group the tab of the plate is the tab of the control.
const tab = useTemplateRef<HTMLElement>('tab')
const { width } = useElementSize(tab, undefined, { box: 'border-box' })
watch(width, (now) => {
  if (now) controlTabWidth.value = Math.ceil(now)
})
const place = computed(() => {
  const buttons = controlPlace.value?.buttons
  return buttons && { left: `${buttons.x}px`, top: `${buttons.y}px`, height: `${buttons.height}px` }
})
</script>

<template>
  <div
    v-if="place"
    ref="tab"
    role="toolbar"
    :aria-label="selected?.control"
    class="pointer-events-auto absolute flex w-max cursor-default items-center gap-px p-0.75 whitespace-nowrap"
    :style="place"
  >
    <ControlPart />
  </div>
</template>
