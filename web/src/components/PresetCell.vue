<script setup lang="ts">
import { computed, useTemplateRef } from 'vue'
import { boxStyle, type Placed } from '../geometry'
import { snapshot } from '../state/panel'
import { actions, differs, resetPreset, savePreset } from '../state/presets'
import IconButton from './IconButton.vue'
import PresetMenu from './PresetMenu.vue'
import SymbolIcon from './SymbolIcon.vue'

// The display, laid out like a control cell: the current preset and its list where a control has its label, with Save
// and Reset beside them (dimmed in the live state), the page shown where it has its value. The name box and the
// buttons reach into the inset: their text and icons sit where a control's do. The accent dot of a changed value
// (`.changed`) marks values or a map that differ from the preset. New, duplicate and delete are in the list.
const props = defineProps<{ place: Placed }>()
const style = computed(() => boxStyle(props.place))
const cell = useTemplateRef<HTMLElement>('cell')
</script>

<template>
  <div ref="cell" class="preset absolute overflow-hidden inset-ring inset-ring-hair-2" :style>
    <PresetMenu :anchor="cell">
      <span class="flex min-w-0 items-center gap-px overflow-hidden">
        <IconButton label="Save preset" class="h-6 w-6.5" :disabled="!actions.save" @click="savePreset">
          <SymbolIcon name="save" />
        </IconButton>
        <IconButton label="Reset to preset" class="h-6 w-6.5" :disabled="!actions.reset" @click="resetPreset">
          <SymbolIcon name="reset" />
        </IconButton>
      </span>
    </PresetMenu>
    <i v-if="differs" class="absolute top-1 right-1 size-1.25 rounded-full bg-accent" aria-label="Differs from the preset" />
    <span v-if="snapshot" class="page absolute right-2.25 bottom-0.75 left-2.25 flex h-6 items-center truncate text-value text-ink-3">
      Page&nbsp;<span class="text-ink-2">{{ snapshot.page }} / {{ snapshot.pages }}</span>
    </span>
  </div>
</template>

<style scoped>
/* A cell too short for the page line below the name line (under 40 px) shows the name line only; `PresetName` queries
   the width. */
.preset {
  container: preset / size;
}
@container preset (max-height: 39.99px) {
  .page {
    display: none;
  }
}
</style>
