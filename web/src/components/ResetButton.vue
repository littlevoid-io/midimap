<script setup lang="ts">
import type { Target } from '../protocol'
import { act } from '../state/panel'
import IconButton from './IconButton.vue'
import SymbolIcon from './SymbolIcon.vue'

// The reset button of the tab bar (shown where `tools` says). It sets the values of the targets of `target` to the
// preset; the map stays.
defineProps<{ target: Target }>()
</script>

<template>
  <IconButton label="Reset to preset" class="h-6 w-6.5" @click="act('reset', target)">
    <SymbolIcon name="reset" />
  </IconButton>
</template>
