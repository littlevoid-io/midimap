<script setup lang="ts">
import { ArrowRight, Minus, Pin, Plus, Repeat2 } from '@lucide/vue'
import { computed, useTemplateRef } from 'vue'
import { lineOf } from '../cells'
import { useFlare } from '../flare'
import { boxStyle, insertBar, type Placed } from '../geometry'
import { lightOf } from '../lights'
import type { Change, ControlState } from '../protocol'
import { dragged, press } from '../state/drag'
import { keysOf } from '../state/keys'
import { begin } from '../state/lasso'
import { click, controls, grouped, picked, SELECTION } from '../state/map'
import { tonesOf, toneStyle } from '../tones'
import ButtonFace from './ButtonFace.vue'
import EncoderFace from './EncoderFace.vue'
import FaderFace from './FaderFace.vue'

// A control on the map. `place`: its rectangle and corners. `insert`: a drop inserts before it. `change`: what the
// previewed edit does to it.
const props = defineProps<{
  control: ControlState
  place: Placed
  selected: boolean
  insert: boolean
  change?: Change
}>()
const FACES = { encoder: EncoderFace, fader: FaderFace }
const BADGES = { added: Plus, replaced: Repeat2, moved: ArrowRight, removed: Minus }
const NAMED = 56
// Tall enough for a legend above its face.
const TALL = 48
const cell = useTemplateRef<HTMLElement>('cell')

const style = computed(() => {
  const change = props.change ? tonesOf(props.change.color).lit : undefined
  return { ...boxStyle(props.place), ...toneStyle(props.control.color), '--change': change }
})
const light = computed(() => lightOf(props.control))
// Too narrow for the name of its control.
const narrow = computed(() => props.place.width < NAMED)
const tall = computed(() => props.place.height >= TALL)
const line = computed(() => lineOf(props.control, props.change, controls.value))
const face = computed(() => FACES[props.control.kind as keyof typeof FACES] ?? ButtonFace)
useFlare(
  cell,
  () => props.control.target,
  () => `${props.control.position} ${props.control.index}`,
)

// The cell is part of what is dragged: its binding, the selected bindings, or its group.
const lifted = computed(() => {
  const target = dragged.value
  if (!target) return false
  if (target.kind === 'control') return target.name === props.control.control
  return target.kind === 'selection' ? props.selected : grouped.value.includes(props.control)
})

// A press on a bound cell can start a drag: of its binding, or of every selected binding when it is one of several;
// a pinned binding stays where it is. On a cell without a binding it can start the selection rectangle, which also
// takes its click.
function pressed(event: PointerEvent): void {
  if (!props.control.target) return begin(event, props.control.control)
  if (props.control.pinned) return
  const many = props.selected && picked.value.length > 1
  press(many ? SELECTION : { kind: 'control', name: props.control.control }, event)
}

function clicked(event: MouseEvent): void {
  if (props.control.target) click(props.control.control, keysOf(event))
}
</script>

<template>
  <button
    ref="cell"
    class="cell"
    :class="[
      control.kind,
      { bound: control.target, auto: control.auto, pinned: control.pinned, selected, lifted, narrow, tall },
      change?.kind,
    ]"
    :style
    :data-control="control.control"
    :data-change="change?.kind"
    @click="clicked"
    @pointerdown="pressed"
  >
    <span class="face"><component :is="face" :control :line :light /></span>
    <Pin v-if="control.pinned" class="pin" aria-label="Pinned" />
    <span v-if="change" class="badge"><component :is="BADGES[change.kind]" class="size-3" :stroke-width="2.6" /></span>
    <span v-if="insert" class="insert" :style="insertBar(place)" />
  </button>
</template>

<style scoped src="./ControlCell.css"></style>
