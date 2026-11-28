<script setup lang="ts">
import { computed, ref, useTemplateRef, watch } from 'vue'
import { lineOf } from '../cells'
import { curveInCell } from '../curves'
import { useFlare, useTouch } from '../flare'
import { boxStyle, insertBar, type Placed } from '../geometry'
import { fallsThrough } from '../layers'
import { LIMITS, lightOf, windowed } from '../lights'
import type { Change, ControlState } from '../protocol'
import { SELECTION } from '../selection'
import { dragged, press } from '../state/drag'
import { keysOf } from '../state/keys'
import { box } from '../state/lasso'
import { shown } from '../state/layers'
import { click, controls, picked, selection } from '../state/panel'
import { drivesInEdit, performing } from '../state/mode'
import { touches } from '../state/touch'
import { tonesOf, toneStyle, TOUCH_STYLE } from '../tones'
import { isHeld, touchLight } from '../touch'
import ButtonFace from './ButtonFace.vue'
import EncoderFace from './EncoderFace.vue'
import FaderFace from './FaderFace.vue'
import ButtonDrive from './perform/ButtonDrive.vue'
import EncoderDrive from './perform/EncoderDrive.vue'
import FaderDrive from './perform/FaderDrive.vue'
import SymbolIcon from './SymbolIcon.vue'

// A control on the panel. `place`: its rectangle and corners. `insert`: a drop inserts before it. `change`: what the
// previewed edit does to it. In `perform` a bound cell carries the gesture of its kind (`perform/`), which drives it;
// in `edit` too while `drivesInEdit`, over the hit area of the gesture only.
const props = defineProps<{
  control: ControlState
  place: Placed
  selected: boolean
  insert: boolean
  change?: Change
}>()
const FACES = { encoder: EncoderFace, fader: FaderFace }
const DRIVES = { encoder: EncoderDrive, fader: FaderDrive, button: ButtonDrive }
const BADGES = { added: 'add', replaced: 'replaced', moved: 'moved', removed: 'remove' } as const
const NAMED = 56
// Tall enough for a legend above its face.
const TALL = 48
const cell = useTemplateRef<HTMLElement>('cell')

// Without a binding: the touches of the control while it is touched (moved or pressed).
const touched = computed(() => (props.control.target ? undefined : touches.value.get(props.control.control)))
const style = computed(() => {
  const change = props.change ? tonesOf(props.change.color).lit : undefined
  const tones = touched.value ? TOUCH_STYLE : toneStyle(props.control.color)
  return { ...boxStyle(props.place), ...tones, '--change': change }
})
// Where the window of a menu with more items than segments starts: it follows the item only at its ends.
const start = ref(0)
watch(
  () => [props.control.kind, props.control.steps, props.control.index ?? 0],
  ([kind, steps, index]) => (start.value = windowed(Number(steps), Number(index), LIMITS[kind] ?? 0, start.value).start),
  { immediate: true },
)
const light = computed(() => (touched.value ? touchLight(props.control) : lightOf(props.control, start.value)))
// A touched button is lit while it is held (`.held`), not by the glow of a touch.
const held = computed(() => touched.value !== undefined && isHeld(props.control))
// Too narrow for the name of its control.
const narrow = computed(() => props.place.width < NAMED)
const tall = computed(() => props.place.height >= TALL)
// A binding of the base layer while another layer is shown: dimmed.
const under = computed(() => fallsThrough(props.control, shown.value))
// While the selection rectangle is dragged, a cell its release selects (`selected`) looks selected and hovered
// (`swept`); the pointer hovers and presses no cell.
const lassoing = computed(() => box.value !== null)
const line = computed(() => lineOf(props.control, props.change, controls.value))
const face = computed(() => FACES[props.control.kind as keyof typeof FACES] ?? ButtonFace)
// The gesture of the cell in `perform`, and over its hit area in `edit` while `drivesInEdit`; none without a binding.
const gesture = computed(() =>
  (performing.value || drivesInEdit.value) && props.control.target
    ? DRIVES[props.control.kind as keyof typeof DRIVES]
    : undefined,
)
useFlare(
  cell,
  () => props.control.target,
  () => `${props.control.position} ${props.control.index}`,
)
useTouch(cell, () => (props.control.kind === 'button' ? undefined : touched.value))

// The cell is part of what is dragged: its binding, the selected bindings, or its group.
const lifted = computed(() => {
  const target = dragged.value
  if (!target) return false
  if (target.kind === 'control') return target.name === props.control.control
  return target.kind === 'selection' ? props.selected : selection.value.members.includes(props.control)
})

// A press on a bound cell can start a drag: of its binding, or of every selected binding when it is one of several;
// a pinned binding and one that falls through (`under`) stay where they are. A press on a cell without a binding starts the selection rectangle (`lasso`),
// which also takes its click. A press and click the gesture of the cell took (`defaultPrevented`) do neither, nor
// does a press of another button than the first (a right press opens the menu, `ActionMenu`).
function pressed(event: PointerEvent): void {
  if (event.button !== 0 || event.defaultPrevented || performing.value || !props.control.target || props.control.pinned || under.value) return
  const many = props.selected && picked.value.length > 1
  press(many ? SELECTION : { kind: 'control', name: props.control.control }, event)
}

function clicked(event: MouseEvent): void {
  if (props.control.target && !performing.value && !event.defaultPrevented) click(props.control.control, keysOf(event))
}
</script>

<template>
  <button
    ref="cell"
    class="cell"
    :class="[
      control.kind,
      { bound: control.target, auto: control.auto, pinned: control.pinned, selected, lifted, narrow, tall, performing },
      { held },
      { under, curved: curveInCell(control, place.width), lassoing, swept: lassoing && selected },
      change?.kind,
    ]"
    :style
    :data-control="control.control"
    :data-change="change?.kind"
    @click="clicked"
    @pointerdown="pressed"
  >
    <span class="face"><component :is="face" :control :line :light /></span>
    <SymbolIcon v-if="control.pinned" name="pin" class="pin" :size="13" filled />
    <i v-if="control.changed" class="changed" />
    <span v-if="change" class="badge"><SymbolIcon :name="BADGES[change.kind]" :size="14" :weight="700" /></span>
    <span v-if="insert" class="insert" :style="insertBar(place)" />
    <component :is="gesture" v-if="gesture" :control />
  </button>
</template>

<style scoped src="./ControlCell.css"></style>
