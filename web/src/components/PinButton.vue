<script setup lang="ts">
import { Pin, PinOff } from '@lucide/vue'
import { computed } from 'vue'
import type { Target } from '../protocol'
import { pin, pinning } from '../state/map'
import { preview } from '../state/preview'
import IconButton from './IconButton.vue'

// The pin toggle of the tab bar. `pinned`: the rows of `target` are pinned now; `noun` names them in the label.
// Under the pointer it previews its edit: the bindings in the way are marked, and the footer says when the pin does
// not fit.
const props = defineProps<{ target: Target; pinned: boolean; noun: string }>()
const label = computed(() => (props.pinned ? `Unpin ${props.noun}` : `Pin ${props.noun} to every page`))
</script>

<template>
  <IconButton
    :label
    class="h-6 w-6.5"
    @pointerenter="preview(pinning(target, !pinned))"
    @pointerleave="preview(null)"
    @click="pin(target, !pinned)"
  >
    <PinOff v-if="pinned" class="size-4" />
    <Pin v-else class="size-4" />
  </IconButton>
</template>
