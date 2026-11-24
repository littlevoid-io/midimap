<script setup lang="ts">
import type { ControlState } from '../protocol'
import { act, recolor } from '../state/panel'
import type { GroupTools } from '../tools'
import ColorMenu from './ColorMenu.vue'
import GroupName from './GroupName.vue'
import IconButton from './IconButton.vue'
import PinButton from './PinButton.vue'
import ResetButton from './ResetButton.vue'
import SymbolIcon from './SymbolIcon.vue'

// The group part of the tab: the name, then sort, color, pin, reset, ungroup and remove; the auto group has sort,
// save to map and remove. Sort shows only where it would change the group (the host tells). `group`: the group part
// of `tools`; `lead`: the first control of the group.
defineProps<{ group: GroupTools; lead: ControlState }>()
</script>

<template>
  <span v-if="group.target.kind === 'auto'" class="flex items-center gap-1.5 px-1.75 text-label font-medium">
    <!-- As tall as the icon buttons, with their radius: the tab's radius less the space around them. -->
    <span class="flex h-6 items-center rounded-control bg-white/12 px-1.5 text-legend font-normal text-ink-2">Auto</span
    >{{ lead.group }}
  </span>
  <GroupName v-else :group="group.target" :name="lead.group" :pinned="group.pinned" />
  <!-- A pinned group is never unsorted: its sort moves nothing. -->
  <IconButton v-if="group.sort" label="Sort by parameter order" class="h-6 w-6.5" @click="act('sort', group.target)">
    <SymbolIcon name="sort" />
  </IconButton>
  <template v-if="group.target.kind === 'group'">
    <ColorMenu label="Color of the group" :color="lead.color" @pick="recolor(group.target, $event)" />
    <PinButton :target="group.target" :pinned="group.pinned" :blocked="group.pinBlocked" noun="group" />
    <ResetButton v-if="group.reset" :target="group.target" />
    <IconButton label="Ungroup" class="h-6 w-6.5" @click="act('ungroup', group.target)"
      ><SymbolIcon name="ungroup"
    /></IconButton>
  </template>
  <IconButton v-else label="Save to map" class="h-6 w-6.5" @click="act('keep', group.target)"
    ><SymbolIcon name="save"
  /></IconButton>
  <IconButton label="Remove group" class="h-6 w-6.5" @click="act('remove', group.target)"
    ><SymbolIcon name="delete"
  /></IconButton>
</template>
