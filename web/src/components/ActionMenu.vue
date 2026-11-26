<script setup lang="ts">
import {
  ContextMenuContent,
  ContextMenuItem,
  ContextMenuLabel,
  ContextMenuPortal,
  ContextMenuRoot,
  ContextMenuSeparator,
  ContextMenuSub,
  ContextMenuSubContent,
  ContextMenuSubTrigger,
  ContextMenuTrigger,
} from 'reka-ui'
import { computed, ref } from 'vue'
import { menuOf } from '../menu'
import { HEADING, ITEM, PLATE } from '../menus'
import type { ControlState } from '../protocol'
import { frame } from '../state/frame'
import { performing } from '../state/mode'
import { act, assign, snapshot } from '../state/panel'
import ActionSections from './ActionSections.vue'
import SymbolIcon from './SymbolIcon.vue'

// The menu of the cell in its slot (right click, a long press on touch), in `edit` only: the actions by source, the
// same on the Shift layer (`With Shift`), and Clear, the `remove` of the binding of the layer shown. A control that
// takes no action shows why.
const props = defineProps<{ control: ControlState }>()
const open = ref(false)
const menu = computed(() => (open.value && snapshot.value ? menuOf(snapshot.value, props.control) : null))
const SEPARATOR = 'mx-1.5 my-1 h-px shrink-0 bg-hair-2'

function clear(): void {
  act('remove', { kind: 'control', name: props.control.control })
}
</script>

<template>
  <ContextMenuRoot v-model:open="open" :modal="false">
    <ContextMenuTrigger as-child :disabled="performing">
      <slot />
    </ContextMenuTrigger>
    <ContextMenuPortal :to="frame().portal">
      <ContextMenuContent v-if="menu" :collision-padding="4" :class="PLATE">
        <ContextMenuLabel v-if="control.kind === 'button'" :class="HEADING">Actions</ContextMenuLabel>
        <ContextMenuItem v-if="menu.refusal" disabled :class="ITEM">{{ menu.refusal }}</ContextMenuItem>
        <template v-else>
          <ActionSections :control="control.control" :sections="menu.shown.sections" />
          <ContextMenuSeparator :class="SEPARATOR" />
          <ContextMenuSub>
            <ContextMenuSubTrigger :class="ITEM">
              <SymbolIcon name="check" :size="16" :class="{ invisible: !menu.shift.checked }" />
              <span class="grow">With Shift</span>
              <SymbolIcon name="submenu" :size="16" class="text-ink-3" />
            </ContextMenuSubTrigger>
            <ContextMenuSubContent :side-offset="4" :collision-padding="4" :class="PLATE">
              <ActionSections :control="control.control" :sections="menu.shift.sections" shift />
              <ContextMenuSeparator :class="SEPARATOR" />
              <ContextMenuItem
                :disabled="!menu.shift.clearable"
                :class="ITEM"
                @select="assign(control.control, '', true)"
              >
                <i class="size-4 shrink-0" />Clear
              </ContextMenuItem>
            </ContextMenuSubContent>
          </ContextMenuSub>
          <ContextMenuSeparator :class="SEPARATOR" />
          <ContextMenuItem :disabled="!menu.shown.clearable" :class="ITEM" @select="clear">
            <i class="size-4 shrink-0" />Clear
          </ContextMenuItem>
        </template>
      </ContextMenuContent>
    </ContextMenuPortal>
  </ContextMenuRoot>
</template>
