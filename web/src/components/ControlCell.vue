<script setup lang="ts">
import { Pin } from '@lucide/vue'
import { computed } from 'vue'
import type { Change, ControlState } from '../protocol'
import { dragged, press } from '../state/drag'
import { keysOf } from '../state/keys'
import { begin } from '../state/lasso'
import { click, grouped, picked, SELECTION } from '../state/map'

// `insert`: a drop inserts before this control. `change`: what the previewed edit does to it.
const props = defineProps<{
  control: ControlState
  selected: boolean
  insert: boolean
  change?: Change
}>()

const place = computed(() => ({
  gridRow: props.control.row,
  gridColumn: props.control.column,
  '--color': props.control.color ? `#${props.control.color}` : 'transparent',
  '--position': props.control.position ?? 0,
  '--change': props.change ? `#${props.change.color}` : undefined,
}))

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
    class="cell"
    :class="[
      control.kind,
      { bound: control.target, auto: control.auto, pinned: control.pinned, selected, insert, lifted },
    ]"
    :style="place"
    :data-control="control.control"
    :data-change="change?.kind"
    @click="clicked"
    @pointerdown="pressed"
  >
    <span class="fill" />
    <span class="head">
      <small>{{ control.control }}</small>
      <b>{{ control.label }}</b>
      <Pin v-if="control.pinned" class="size-2.5 shrink-0 self-center text-dim" aria-label="Pinned" />
    </span>
    <span class="text">{{ control.text }}</span>
  </button>
</template>

<!-- Placeholder look until the Look phase. The order of the rules decides which outline shows. -->
<style scoped>
.cell {
  position: relative;
  isolation: isolate;
  display: flex;
  flex-direction: column;
  /* Chromium 132 (the Web Render TOP) does not stretch the children of a button: a long label got no ellipsis. */
  align-items: stretch;
  justify-content: center;
  gap: 1px;
  min-width: 0;
  padding: 3px 8px 6px;
  overflow: hidden;
  border: 1px solid var(--color-line);
  border-radius: 4px;
  background: var(--color-panel);
  text-align: left;
  opacity: 0.45;
  /* A drag from a cell without a binding starts the selection rectangle. */
  cursor: crosshair;
  transition:
    background-color 80ms,
    opacity 80ms;
}
/* Pointer states: under the pointer, pressed (also by touch). */
@media (hover: hover) {
  .cell:hover {
    background: color-mix(in srgb, var(--color-panel), var(--color-ink) 7%);
    opacity: 0.7;
  }
}
.cell:active {
  background: color-mix(in srgb, var(--color-panel), var(--color-ink) 14%);
}
.cell.encoder {
  border-radius: 14px 14px 4px 4px;
}
.cell.bound {
  border-top: 2px solid var(--color);
  opacity: 1;
  cursor: grab;
}
.cell.bound.pinned {
  cursor: default;
}
.cell.lifted {
  opacity: 0.4;
}
.cell.auto {
  border-top-style: dashed;
}
.cell.selected {
  outline: 2px solid var(--color-accent);
  outline-offset: 1px;
}
.cell.insert {
  box-shadow: -5px 0 0 -1px var(--color-accent);
  opacity: 1;
}
.cell[data-change] {
  outline: 2px dashed var(--change);
  outline-offset: 1px;
  opacity: 1;
}
.cell[data-change='removed'] {
  outline-color: var(--color-dim);
  opacity: 0.45;
}
.head {
  display: flex;
  align-items: baseline;
  gap: 6px;
}
small {
  color: var(--color-dim);
  font-size: 10px;
}
b,
.text {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
b {
  flex: 1;
  min-width: 0;
}
.text {
  min-height: 1.25em;
  color: var(--color-dim);
}
.fill {
  position: absolute;
  z-index: -1;
  bottom: 0;
  left: 0;
  width: calc(var(--position, 0) * 100%);
  height: 3px;
  background: var(--color);
}
.cell.button.bound .fill {
  width: 100%;
  height: 100%;
  opacity: calc(0.08 + var(--position, 0) * 0.3);
}
</style>
