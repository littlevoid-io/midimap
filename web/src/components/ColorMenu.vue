<script setup lang="ts">
import {
  ColorSwatchPickerItem,
  ColorSwatchPickerItemSwatch,
  ColorSwatchPickerRoot,
  PopoverContent,
  PopoverPortal,
  PopoverRoot,
  PopoverTrigger,
} from 'reka-ui'
import { ref } from 'vue'
import { SWATCHES } from '../colors'
import { frame } from '../state/frame'
import { tonesOf } from '../tones'
import IconButton from './IconButton.vue'

// The color button of the tab bar: a popover with the swatches. `color`: the color shown now (`rrggbb`). Radii nest:
// the popover (plate, 14) is its button (control, 6) and its padding (8).
defineProps<{ label: string; color: string | null }>()
const emit = defineEmits<{ pick: [color: string] }>()
const open = ref(false)

// '' picks the default color.
function pick(color: string): void {
  open.value = false
  emit('pick', color)
}
</script>

<template>
  <PopoverRoot v-model:open="open">
    <PopoverTrigger as-child>
      <IconButton :label class="h-6 w-6.5">
        <i class="size-3 rounded-full" :style="{ background: color ? tonesOf(color).lit : 'var(--color-ink-2)' }" />
      </IconButton>
    </PopoverTrigger>
    <PopoverPortal :to="frame().portal">
      <PopoverContent
        side="bottom"
        align="start"
        :side-offset="6"
        :collision-padding="4"
        class="z-20 flex flex-col gap-2 rounded-plate bg-glass p-2 inset-ring inset-ring-hair-2 backdrop-blur-glass"
      >
        <ColorSwatchPickerRoot :model-value="`#${color}`" class="grid grid-cols-7 gap-1">
          <ColorSwatchPickerItem
            v-for="swatch in SWATCHES"
            :key="swatch"
            :value="`#${swatch}`"
            class="rounded-full outline-offset-1 outline-ink-1 data-highlighted:outline-1 data-[state=checked]:outline-2"
            @select="pick(swatch)"
          >
            <ColorSwatchPickerItemSwatch
              class="block size-5 rounded-full"
              :style="{ background: tonesOf(swatch).lit }"
            />
          </ColorSwatchPickerItem>
        </ColorSwatchPickerRoot>
        <button
          class="h-6 rounded-control px-2 text-value text-ink-2 hover:bg-white/14 hover:text-ink-1"
          @click="pick('')"
        >
          Default color
        </button>
      </PopoverContent>
    </PopoverPortal>
  </PopoverRoot>
</template>
