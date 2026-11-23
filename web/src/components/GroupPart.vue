<script setup lang="ts">
import { computed } from 'vue'
import type { ControlState, Target } from '../protocol'
import { holds } from '../selection'
import { act, recolor, selection } from '../state/panel'
import { unpinnable, unsorted } from '../state/pages'
import ColorMenu from './ColorMenu.vue'
import GroupName from './GroupName.vue'
import IconButton from './IconButton.vue'
import PinButton from './PinButton.vue'
import ResetButton from './ResetButton.vue'
import SymbolIcon from './SymbolIcon.vue'

// The group part of the tab: the name, then sort, color, pin, reset, ungroup and remove; the auto group has sort,
// save to map and remove. Sort shows only where it would change the group (the host tells). `group`: the group of the
// selection; `lead`: its first control.
const props = defineProps<{ group: Target; lead: ControlState }>()
// A pinned group does not move until it is unpinned.
const fixed = computed(() => props.group.kind === 'group' && selection.value.members.every((control) => control.pinned))
const sortable = computed(() => holds(unsorted.value, props.group))
</script>

<template>
  <span v-if="group.kind === 'auto'" class="flex items-center gap-1.5 px-1.75 text-label font-medium">
    <!-- As tall as the icon buttons, with their radius: the tab's radius less the space around them. -->
    <span class="flex h-6 items-center rounded-control bg-white/12 px-1.5 text-legend font-normal text-ink-2">Auto</span
    >{{ lead.group }}
  </span>
  <GroupName v-else :group :name="lead.group" :pinned="fixed" />
  <!-- A pinned group is never unsorted: its sort moves nothing. -->
  <IconButton v-if="sortable" label="Sort by parameter order" class="h-6 w-6.5" @click="act('sort', group)">
    <SymbolIcon name="sort" />
  </IconButton>
  <template v-if="group.kind === 'group'">
    <ColorMenu label="Color of the group" :color="lead.color" @pick="recolor(group, $event)" />
    <PinButton :target="group" :pinned="fixed" :blocked="!fixed && holds(unpinnable, group)" noun="group" />
    <ResetButton :target="group" :controls="selection.members" />
    <IconButton label="Ungroup" class="h-6 w-6.5" @click="act('ungroup', group)"
      ><SymbolIcon name="ungroup"
    /></IconButton>
  </template>
  <IconButton v-else label="Save to map" class="h-6 w-6.5" @click="act('keep', group)"
    ><SymbolIcon name="save"
  /></IconButton>
  <IconButton label="Remove group" class="h-6 w-6.5" @click="act('remove', group)"
    ><SymbolIcon name="delete"
  /></IconButton>
</template>
