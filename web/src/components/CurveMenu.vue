<script setup lang="ts">
import { PopoverContent, PopoverPortal, PopoverRoot, PopoverTrigger } from 'reka-ui'
import { ref } from 'vue'
import { CHOICES, curveName, curveTone, LINEAR, ROWS } from '../curves'
import { frame } from '../state/frame'
import CurveIcon from './CurveIcon.vue'
import IconButton from './IconButton.vue'
import SymbolIcon from './SymbolIcon.vue'

// The curve button of the tab bar and of the curve indicators: it shows the curve, accented when it is not linear
// (`muted`: a linear one dimmed), and a neutral icon for curves that differ (`curve` null). Its popover has the
// families across, their variants down and linear apart, and names the curve under the pointer, else the current
// one. Attributes (size, placement) go to the button.
defineOptions({ inheritAttrs: false })
defineProps<{ label: string; curve: string | null; muted?: boolean }>()
const emit = defineEmits<{ pick: [curve: string] }>()
const open = ref(false)
const hovered = ref('')

function pick(curve: string): void {
  open.value = false
  emit('pick', curve)
}
</script>

<template>
  <PopoverRoot v-model:open="open" @update:open="hovered = ''">
    <PopoverTrigger as-child>
      <IconButton :label v-bind="$attrs">
        <CurveIcon v-if="curve" :curve class="size-4" :class="curveTone(curve, muted)" />
        <SymbolIcon v-else name="curves" />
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
        <div class="grid grid-flow-col gap-1" :style="{ gridTemplateRows: `repeat(${ROWS}, auto)` }">
          <button
            v-for="choice in CHOICES"
            :key="choice"
            :aria-label="curveName(choice)"
            :aria-pressed="choice === curve"
            class="flex size-7 items-center justify-center rounded-control text-ink-2 hover:bg-white/14 hover:text-ink-1 aria-pressed:bg-white/14 aria-pressed:text-accent"
            @pointerenter="hovered = choice"
            @pointerleave="hovered = ''"
            @click="pick(choice)"
          >
            <CurveIcon :curve="choice" class="size-5" />
          </button>
        </div>
        <div class="flex items-center gap-2">
          <button
            :aria-pressed="curve === LINEAR"
            class="flex h-6 items-center gap-1.5 rounded-control px-2 text-value text-ink-2 hover:bg-white/14 hover:text-ink-1 aria-pressed:bg-white/14"
            @pointerenter="hovered = LINEAR"
            @pointerleave="hovered = ''"
            @click="pick(LINEAR)"
          >
            <CurveIcon :curve="LINEAR" class="size-4" />
            Linear
          </button>
          <span class="ml-auto pr-1 text-value text-ink-3">{{ curveName(hovered || curve) }}</span>
        </div>
      </PopoverContent>
    </PopoverPortal>
  </PopoverRoot>
</template>
