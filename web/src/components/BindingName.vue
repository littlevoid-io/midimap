<script setup lang="ts">
import { computed } from 'vue'
import { handleOf } from '../selection'
import { selection } from '../state/panel'
import { tools } from '../state/tools'
import DragName from './DragName.vue'

// The name of the selected bindings outside a group view in the tab bar: dragged, it moves them as a drag of their
// cells does. Pinned bindings and bindings that fall through from another layer do not move: the name is plain
// text then.
const handle = computed(() => handleOf(selection.value))
</script>

<template>
  <template v-if="handle">
    <span v-if="handle.fixed || !tools.clear" class="flex h-6 items-center px-1.75 text-label font-medium">{{ handle.text }}</span>
    <DragName v-else v-bind="handle" />
  </template>
</template>
