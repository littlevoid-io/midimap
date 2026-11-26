<script setup lang="ts">
import { ContextMenuItem, ContextMenuSub, ContextMenuSubContent, ContextMenuSubTrigger } from 'reka-ui'
import type { Section } from '../menu'
import { assign } from '../state/panel'
import { ITEM, LIST } from '../menus'
import PanelTooltip from './PanelTooltip.vue'
import SymbolIcon from './SymbolIcon.vue'

// The actions of `ActionMenu` by source, a submenu each; a pick binds `control` to it (`shift`: on the Shift layer).
// The source and the action of the control are checked. An item shows the label, its tooltip the name. A submenu stays in the element of its menu: in the shadow
// tree of the panel, Reka tells a press in a layer portalled apart from a press outside its menu by the DOM only.
defineProps<{ control: string; sections: Section[]; shift?: boolean }>()
</script>

<template>
  <ContextMenuSub v-for="section in sections" :key="section.source">
    <ContextMenuSubTrigger :class="ITEM">
      <SymbolIcon name="check" :size="16" :class="{ invisible: !section.checked }" />
      <span class="grow">{{ section.source }}</span>
      <SymbolIcon name="submenu" :size="16" class="text-ink-3" />
    </ContextMenuSubTrigger>
    <ContextMenuSubContent :side-offset="4" :collision-padding="4" :class="LIST">
      <PanelTooltip v-for="choice in section.choices" :key="choice.target" :text="choice.name">
        <ContextMenuItem :class="ITEM" @select="assign(control, choice.target, shift)">
          <SymbolIcon name="check" :size="16" :class="{ invisible: !choice.checked }" />
          <span class="truncate">{{ choice.label }}</span>
        </ContextMenuItem>
      </PanelTooltip>
    </ContextMenuSubContent>
  </ContextMenuSub>
</template>
