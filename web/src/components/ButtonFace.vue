<script setup lang="ts">
import { computed } from 'vue'
import { LINE_TONES, NAME, type Line } from '../cells'
import { isIcon } from '../icons'
import { iconLightOf, type Light } from '../lights'
import type { ControlState } from '../protocol'
import ButtonLight from './ButtonLight.vue'
import LightIcon from './LightIcon.vue'

// A button. Bound: its label, and below it its light with the item of a menu; unbound: the printed legend and a
// neutral dash. With a printed icon the icon is its light (`LightIcon`), in the middle of the cell, under the label.
// The name takes the place of the legend, and on an icon also of the label; else it ends the light line. A recall
// warning shows below an icon. While the pointer would press the button (`--hover`), an outline frames the light.
const props = defineProps<{ control: ControlState; line: Line; light: Light }>()
const icon = computed(() => (isIcon(props.control.icon) ? props.control.icon : null))
const bound = computed(() => Boolean(props.control.target))
// An icon bound to an action (the page buttons) keeps its legend: the icon says what it does.
const labelled = computed(() => bound.value && !(icon.value && props.control.type === 'action'))
const showsLegend = computed(() => props.control.legend && !labelled.value)
</script>

<template>
  <span v-if="icon" class="absolute inset-0 flex items-center justify-center">
    <LightIcon :name="icon" :light="iconLightOf(light, control.position)" data-led />
  </span>
  <span v-if="showsLegend || icon" class="absolute top-1.5 left-2.25" :class="NAME">{{ control.control }}</span>
  <span class="line">
    <span
      v-if="showsLegend"
      class="absolute top-1.25 right-2.25 left-2.25 truncate text-legend text-ink-3 in-[.names]:hidden"
      :class="{ over: icon }"
    >
      {{ control.legend }}
    </span>
    <span
      v-if="labelled"
      class="absolute top-1.25 left-2.25 truncate text-label font-medium"
      :class="[control.pinned ? 'right-6' : 'right-2.25', { 'in-[.names]:hidden': icon }]"
    >
      {{ control.label }}
    </span>
    <span v-if="!icon" class="light absolute right-2.25 bottom-1.75 left-2.25 flex h-2 items-center gap-1.75">
      <ButtonLight :light data-led />
      <span
        v-if="control.type === 'menu' || line.tone !== 'value'"
        class="text min-w-0 truncate text-value"
        :class="LINE_TONES[line.tone]"
      >
        {{ line.text }}
      </span>
      <span v-if="!showsLegend" class="ml-auto" :class="NAME">{{ control.control }}</span>
    </span>
  </span>
  <span
    v-if="icon && line.tone === 'warning'"
    class="absolute right-2.25 bottom-1.25 left-2.25 truncate text-value"
    :class="LINE_TONES.warning"
  >
    {{ line.text }}
  </span>
</template>

<style scoped>
/* The light (`ButtonLight`, `LightIcon`) is positioned. */
[data-led]::after {
  content: '';
  position: absolute;
  inset: -3px;
  border: 1.5px solid var(--lit);
  border-radius: 5.5px;
  opacity: var(--hover);
  pointer-events: none;
}
[data-icon][data-led]::after {
  border-radius: 9px;
}
/* The label line and the light line, each placed on its own. A cell too short for both (`face` container,
   `ControlCell.css`: under 34 px) shows them as one line: the label or the legend, then the light without its text;
   a legend over a printed icon is left out. */
.line {
  display: contents;
}
@container face (max-height: 33.99px) {
  .line {
    position: absolute;
    inset: 0 9px;
    display: flex;
    align-items: center;
    gap: 7px;
  }
  .line > * {
    position: static;
  }
  .line > :not(.light) {
    flex: 1;
    min-width: 0;
  }
  .light {
    flex: none;
    margin-left: auto;
  }
  .text,
  .over {
    display: none;
  }
}
</style>
