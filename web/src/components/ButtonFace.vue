<script setup lang="ts">
import { computed } from 'vue'
import { LINE_TONES, NAME, type Line } from '../cells'
import { isIcon, ICONS } from '../icons'
import { iconLightOf, type Light } from '../lights'
import type { ControlState } from '../protocol'
import ButtonLight from './ButtonLight.vue'
import LightIcon from './LightIcon.vue'

// A button. With a printed icon the icon is its face and its light (`LightIcon`), below the band of the legend on a
// tall cell (also on one whose legend sits on the cell joined to it); the label is left to the tab and the footer.
// Else, bound: label, light and the item of a menu; unbound: the printed legend and a neutral dash. The name takes
// the place of the legend, also on an icon without one; else it ends the light line.
const props = defineProps<{ control: ControlState; line: Line; light: Light }>()
const icon = computed(() => (isIcon(props.control.icon) ? ICONS[props.control.icon] : null))
const bound = computed(() => Boolean(props.control.target))
const showsLegend = computed(() => props.control.legend && (icon.value || !bound.value))
</script>

<template>
  <span v-if="showsLegend" class="absolute top-1.75 left-2.25 text-legend text-ink-3 in-[.names]:hidden">
    {{ control.legend }}
  </span>
  <span v-if="showsLegend || icon" class="absolute top-2 left-2.25" :class="NAME">{{ control.control }}</span>
  <span v-if="icon" class="absolute inset-0 flex items-center justify-center in-[.tall]:top-5 in-[.tall]:bottom-1">
    <LightIcon :icon :light="iconLightOf(control)" />
  </span>
  <template v-else>
    <span
      v-if="bound"
      class="absolute top-1.5 left-2.25 truncate text-label font-medium"
      :class="control.pinned ? 'right-6' : 'right-2.25'"
    >
      {{ control.label }}
    </span>
    <span class="absolute right-2.25 bottom-1.75 left-2.25 flex h-2 items-center gap-1.75">
      <ButtonLight :light />
      <span
        v-if="control.type === 'menu' || line.tone !== 'value'"
        class="min-w-0 truncate text-value"
        :class="LINE_TONES[line.tone]"
      >
        {{ line.text }}
      </span>
      <span v-if="!showsLegend" class="ml-auto" :class="NAME">{{ control.control }}</span>
    </span>
  </template>
</template>
