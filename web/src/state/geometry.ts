// The panel laid out in the pixels of the page: the place of every control, and the plate of what is selected.
import { computed, ref } from 'vue'
import { place, type Placed } from '../geometry'
import { controlTab, enclose } from '../plate'
import { grid } from '../tracks'
import { binding, controls, selected, selection } from './panel'
import { selectedRestorable } from './pages'

// The size of the area the controls fill, and the width of the tab of the selection; set by the components that
// own them.
export const bounds = ref({ width: 0, height: 0 })
export const tabWidth = ref(0)

const layout = computed(() => grid(controls.value, bounds.value))
// Every control with its place, in profile order; and the places by control.
export const laid = computed(() =>
  controls.value.map((control) => ({ control, place: place(control, controls.value, layout.value) })),
)
export const placed = computed(
  () => new Map<string, Placed>(laid.value.map((cell) => [cell.control.control, cell.place])),
)

// What the plate holds: the group of the selection, else the selected bindings, else the selected controls a restore
// would bind. The first one carries the tab.
export const enclosed = computed(() => {
  const { members, bound } = selection.value
  return members.length ? members : bound.length ? bound : selectedRestorable.value
})

export const enclosure = computed(() => {
  const cells = enclosed.value.flatMap((control) => placed.value.get(control.control) ?? [])
  return cells.length && tabWidth.value ? enclose(cells, tabWidth.value, bounds.value.width) : null
})

// The tab of the one selected binding of a group, beside the group tab; null otherwise. Its buttons are
// `controlTabWidth` wide (set by `ControlTab`).
export const controlTabWidth = ref(0)
export const controlPlace = computed(() => {
  const group = enclosure.value?.tab
  const control = binding.value && selection.value.group ? selected.value : null
  const cell = control && placed.value.get(control.control)
  return group && cell ? controlTab(group, cell, controlTabWidth.value, bounds.value.width) : null
})
