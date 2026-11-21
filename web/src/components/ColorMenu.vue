<script setup lang="ts">
import { Palette } from '@lucide/vue'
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
import IconButton from './IconButton.vue'

// The color button of the tab bar: a popover with the swatches. `color`: the color shown now (`rrggbb`).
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
      <IconButton :label class="p-0.5"><Palette class="size-3.5" /></IconButton>
    </PopoverTrigger>
    <PopoverPortal>
      <PopoverContent
        side="bottom"
        align="start"
        :side-offset="6"
        :collision-padding="4"
        class="z-20 flex flex-col gap-2 rounded-sm border border-line bg-ground p-2"
      >
        <ColorSwatchPickerRoot :model-value="`#${color}`" class="grid grid-cols-7 gap-1">
          <ColorSwatchPickerItem
            v-for="swatch in SWATCHES"
            :key="swatch"
            :value="`#${swatch}`"
            class="rounded-sm outline-offset-1 outline-ink data-highlighted:outline-1 data-[state=checked]:outline-2"
            @select="pick(swatch)"
          >
            <ColorSwatchPickerItemSwatch class="block size-5 rounded-sm bg-(--reka-color-swatch-color)" />
          </ColorSwatchPickerItem>
        </ColorSwatchPickerRoot>
        <button class="rounded-sm border border-line px-2 py-0.5 hover:bg-ink/15" @click="pick('')">
          Default color
        </button>
      </PopoverContent>
    </PopoverPortal>
  </PopoverRoot>
</template>
