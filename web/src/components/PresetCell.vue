<script setup lang="ts">
import { computed } from 'vue'
import { boxStyle, type Placed } from '../geometry'
import { snapshot } from '../state/map'
import { actions, createPreset, removePreset, resetPreset, savePreset } from '../state/presets'
import IconButton from './IconButton.vue'
import PresetMenu from './PresetMenu.vue'
import PresetName from './PresetName.vue'
import SymbolIcon from './SymbolIcon.vue'

// The display while presets are on: the current preset with the list of presets, the page at the top right, and the
// preset actions below; disabled ones are dimmed in place. Delete is immediate: the host makes it an undo step.
const props = defineProps<{ place: Placed }>()
const style = computed(() => boxStyle(props.place))
</script>

<template>
  <div class="absolute flex flex-col justify-between inset-ring inset-ring-hair-2 px-1.25 pt-1 pb-1" :style>
    <span class="flex min-w-0 items-start justify-between gap-1">
      <span class="flex min-w-0 items-center">
        <PresetName />
        <PresetMenu />
      </span>
      <span v-if="snapshot" class="shrink-0 pt-0.75 pr-1 text-value whitespace-nowrap text-ink-3">
        {{ snapshot.page }} / {{ snapshot.pages }}
      </span>
    </span>
    <span class="flex items-center gap-px">
      <IconButton label="New preset" class="h-6 w-6.5" :disabled="!actions.create" @click="createPreset">
        <SymbolIcon name="create" />
      </IconButton>
      <IconButton label="Save preset" class="h-6 w-6.5" :disabled="!actions.save" @click="savePreset">
        <SymbolIcon name="save" />
      </IconButton>
      <IconButton label="Reset to preset" class="h-6 w-6.5" :disabled="!actions.reset" @click="resetPreset">
        <SymbolIcon name="reset" />
      </IconButton>
      <IconButton label="Delete preset" class="h-6 w-6.5" :disabled="!actions.remove" @click="removePreset">
        <SymbolIcon name="delete" />
      </IconButton>
    </span>
  </div>
</template>
