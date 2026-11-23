<script setup lang="ts">
import { ref, useTemplateRef } from 'vue'
import { overflows } from '../overflow'
import { LIVE } from '../presets'
import { createPreset, current, duplicatePreset, recall, removePreset } from '../state/presets'
import IconButton from './IconButton.vue'
import PanelTooltip from './PanelTooltip.vue'
import SymbolIcon from './SymbolIcon.vue'

// A row of the preset list: `name` ('' for the live state, with its icon). A click recalls it; the current one is
// checked. Duplicate and delete show while the row is hovered or holds keyboard focus, and keep their place when
// hidden. Delete stands apart and turns to the warning tone: it acts at once (undo brings the preset back). The live
// state duplicates into a new preset, from the place of delete. A cut name shows in full in the tooltip.
const props = defineProps<{ name: string }>()
const emit = defineEmits<{ close: [] }>()
const text = useTemplateRef<HTMLElement>('text')
const clipped = ref(false)
const ACTION = 'size-6 shrink-0 opacity-0 group-hover:opacity-100 group-has-focus-visible:opacity-100'

function pick(): void {
  emit('close')
  recall(props.name)
}

function create(): void {
  emit('close')
  createPreset()
}
</script>

<template>
  <div class="group flex h-7 shrink-0 items-center rounded-control pr-0.5 hover:bg-white/14 has-focus-visible:bg-white/14">
    <PanelTooltip :text="name" :disabled="!clipped">
      <button
        class="flex h-full min-w-0 grow items-center gap-1.5 pr-2 pl-1.5 text-left text-label outline-none group-hover:text-ink-1"
        :class="name === current ? 'text-ink-1' : 'text-ink-2'"
        :aria-current="name === current"
        @pointerenter="clipped = overflows(text)"
        @focus="clipped = overflows(text)"
        @click="pick"
      >
        <SymbolIcon name="check" :size="16" :class="{ invisible: name !== current }" />
        <SymbolIcon v-if="!name" name="live" :size="16" class="-ml-0.5 text-ink-3" />
        <span ref="text" class="truncate">{{ name || LIVE }}</span>
      </button>
    </PanelTooltip>
    <template v-if="!name">
      <i class="size-6 shrink-0" />
      <IconButton :label="`New preset from ${LIVE}`" :class="ACTION" class="ml-1.5" @click="create">
        <SymbolIcon name="duplicate" :size="16" />
      </IconButton>
    </template>
    <template v-else>
      <IconButton :label="`Duplicate ${name}`" :class="ACTION" @click="duplicatePreset(name)">
        <SymbolIcon name="duplicate" :size="16" />
      </IconButton>
      <IconButton
        :label="`Delete ${name}`"
        :class="ACTION"
        class="ml-1.5 hover:text-alert"
        @click="removePreset(name)"
      >
        <SymbolIcon name="delete" :size="16" />
      </IconButton>
    </template>
  </div>
</template>
