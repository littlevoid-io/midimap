<script setup lang="ts">
import { SwitchRoot, SwitchThumb } from 'reka-ui'
import { computed } from 'vue'
import { mode, performing, switchMode } from '../state/mode'
import PanelTooltip from './PanelTooltip.vue'
import SymbolIcon from './SymbolIcon.vue'

// The mode of the mapper: a lock switch; the host holds it, so a switch changes every page. `edit`: the open lock on
// the left over `well`; `perform`: the closed lock on the right over red. The thumb is a surface of the panel
// (`raised`), as high as the track. The two fills clip each other at the same edge, which sweeps with the thumb; at
// rest one fills the track. The state is read from `aria-checked`: the tooltip
// trigger overwrites `data-state` of the root.
// The tooltip names what a click does.
const label = computed(() => (performing.value ? 'Switch to edit mode' : 'Switch to perform mode'))

function toggle(checked: boolean): void {
  switchMode(checked ? 'perform' : 'edit')
}
</script>

<template>
  <PanelTooltip :text="label">
    <SwitchRoot
      :model-value="performing"
      aria-label="Perform mode"
      class="group relative h-5 w-9 flex-none cursor-pointer rounded-full focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-rim"
      @update:model-value="toggle"
    >
      <span
        class="absolute inset-0 rounded-full bg-error-dim transition-[clip-path] duration-150 ease-out [clip-path:inset(0_100%_0_0)] group-aria-checked:[clip-path:inset(0_0_0_0)]"
      />
      <span
        class="absolute inset-0 rounded-full bg-well inset-ring inset-ring-hair-2 transition-[clip-path] duration-150 ease-out [clip-path:inset(0_0_0_0)] group-aria-checked:[clip-path:inset(0_0_0_100%)]"
      />
      <SwitchThumb
        class="absolute top-0 left-0 grid size-5 place-items-center rounded-full bg-raised text-ink-1 inset-ring inset-ring-hair-2 transition-[translate] duration-150 ease-out group-hover:brightness-125 group-aria-checked:translate-x-4"
      >
        <SymbolIcon :name="mode" :size="12" />
      </SwitchThumb>
    </SwitchRoot>
  </PanelTooltip>
</template>
