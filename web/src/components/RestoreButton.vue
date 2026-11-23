<script setup lang="ts">
import { SELECTION } from '../selection'
import { acting, restore } from '../state/panel'
import { selectedRestorable } from '../state/pages'
import { preview } from '../state/preview'
import IconButton from './IconButton.vue'
import SymbolIcon from './SymbolIcon.vue'

// The restore button of the tab bar: shown while a selected control has a default binding (profile) it is not at.
// Under the pointer it previews its edit.
</script>

<template>
  <IconButton
    v-if="selectedRestorable.length"
    :label="selectedRestorable.length > 1 ? 'Restore defaults' : 'Restore default'"
    class="h-6 w-6.5"
    @pointerenter="preview(acting('restore', SELECTION))"
    @pointerleave="preview(null)"
    @click="restore"
  >
    <SymbolIcon name="restore" />
  </IconButton>
</template>
