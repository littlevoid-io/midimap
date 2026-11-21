<script setup lang="ts">
import { computed } from 'vue'
import type { Change, ControlState } from '../protocol'
import { press } from '../state/drag'
import { select } from '../state/map'

// `insert`: a drop inserts before this control. `change`: what the previewed edit does to it.
const props = defineProps<{
  control: ControlState
  selected: boolean
  grouped: boolean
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

function pressed(event: PointerEvent): void {
  if (props.control.target) press({ source: props.control.control }, event)
}
</script>

<template>
  <button
    class="cell"
    :class="[control.kind, { bound: control.target, auto: control.auto, grouped, selected, insert }]"
    :style="place"
    :data-control="control.control"
    :data-change="change?.kind"
    @click="select(control.control)"
    @pointerdown="pressed"
  >
    <span class="fill" />
    <span class="head">
      <small>{{ control.control }}</small>
      <b>{{ control.label }}</b>
    </span>
    <span class="text">{{ control.text }}</span>
  </button>
</template>

<!-- Placeholder look until the GUI phase. The order of the rules decides which outline shows. -->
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
}
.cell.encoder {
  border-radius: 14px 14px 4px 4px;
}
.cell.bound {
  border-top: 2px solid var(--color);
  opacity: 1;
}
.cell.auto {
  border-top-style: dashed;
}
.cell.grouped {
  outline: 1px solid var(--color-dim);
  outline-offset: 2px;
}
.cell.grouped:where(.auto) {
  outline: 1px dashed var(--color-auto);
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
