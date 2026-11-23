<script setup lang="ts">
import { computed } from 'vue'
import type { Target } from '../protocol'
import { pin, pinning } from '../state/panel'
import { preview } from '../state/preview'
import IconButton from './IconButton.vue'
import SymbolIcon from './SymbolIcon.vue'

// The pin toggle of the tab bar. `pinned`: the rows of `target` are pinned now; `noun` names them in the label.
// Under the pointer it previews its edit: the bindings in the way are marked, and the footer says when the pin does
// not fit. `blocked`: the pin does not fit (the host tells): the icon is muted and a click only says why again.
const props = defineProps<{ target: Target; pinned: boolean; noun: string; blocked?: boolean }>()
const label = computed(() => (props.pinned ? `Unpin ${props.noun}` : `Pin ${props.noun} to every page`))

function press(): void {
  if (props.blocked) preview(pinning(props.target, true), true)
  else pin(props.target, !props.pinned)
}
</script>

<template>
  <IconButton
    :label
    class="h-6 w-6.5"
    :class="{ 'opacity-35': blocked }"
    @pointerenter="preview(pinning(target, !pinned))"
    @pointerleave="preview(null)"
    @click="press"
  >
    <SymbolIcon v-if="pinned" name="unpin" />
    <SymbolIcon v-else name="pin" />
  </IconButton>
</template>
