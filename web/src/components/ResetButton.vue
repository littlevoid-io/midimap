<script setup lang="ts">
import { computed } from 'vue'
import type { ControlState, Target } from '../protocol'
import { act } from '../state/panel'
import IconButton from './IconButton.vue'
import SymbolIcon from './SymbolIcon.vue'

// The reset button of the tab bar: shown while one of `controls` (those of `target` on the page shown) differs from
// the current preset. It sets the values of the targets of `target` to the preset; the map stays.
const props = defineProps<{ target: Target; controls: ControlState[] }>()
const changed = computed(() => props.controls.some((control) => control.changed))
</script>

<template>
  <IconButton v-if="changed" label="Reset to preset" class="h-6 w-6.5" @click="act('reset', target)">
    <SymbolIcon name="reset" />
  </IconButton>
</template>
