// What is selected: nothing, one control, several controls, or a whole group.
import type { ControlState, Target } from './protocol'

export interface Selection {
  // Told by the selected bindings; selected controls without one count only where no binding is selected. `group`:
  // several bindings that are exactly the controls of one group; one binding outside it makes them `controls`. One
  // binding stays `control`, also when it is the only control of its group.
  kind: 'none' | 'control' | 'controls' | 'group'
  // The selected controls, in profile order, and those with a binding.
  picked: ControlState[]
  bound: ControlState[]
  // The one control of `control`; else null.
  control: ControlState | null
  // The group every selected binding is in (of the map, or the auto group), and its controls; else null and none.
  group: Target | null
  members: ControlState[]
}

// The bindings of the selected controls: the host holds the selection.
export const SELECTION: Target = { kind: 'selection', name: '' }

function inGroup(control: ControlState, lead: ControlState | undefined): boolean {
  return Boolean(lead?.group) && control.group === lead?.group && control.auto === lead.auto
}

// The selection of `picked` among `controls`. The control states cover the page shown only: a group is whole when
// its controls on the page shown are selected, whatever it has on other pages.
export function classify(picked: ControlState[], controls: ControlState[]): Selection {
  const bound = picked.filter((control) => control.target)
  const counted = bound.length ? bound : picked
  const lead = bound.every((control) => inGroup(control, bound[0])) ? bound[0] : undefined
  const members = controls.filter((control) => inGroup(control, lead))
  const group: Target | null = lead && members.length ? { kind: lead.auto ? 'auto' : 'group', name: lead.group } : null
  const found = { picked, bound, control: counted.length === 1 ? counted[0] : null, group, members }
  if (counted.length < 2) return { kind: counted.length ? 'control' : 'none', ...found }
  // Every selected binding is in the group: as many as it has controls means all of them.
  return { kind: group && bound.length === members.length ? 'group' : 'controls', ...found }
}

// What the parameters button opens: a whole group, the selected bindings, or the binding of the one selected
// control; null while no selected binding drives a parameter (an action drives none).
export function parametersOf(selection: Selection): Target | null {
  if (selection.kind === 'group') return selection.group
  if (!selection.bound.some((control) => control.type !== 'action')) return null
  return selection.kind === 'controls' ? SELECTION : { kind: 'control', name: selection.bound[0].control }
}

// The drag handle of selected bindings in the tab bar: what it drags, as a cell drag of the selection would, its
// text and tooltip. `fixed`: every binding is pinned, so nothing would move.
export interface Handle {
  target: Target
  text: string
  tip: string
  fixed: boolean
}

// The handle of several selected bindings, or of the one, named by its control (the cell shows the parameter label);
// null without a selected binding or for a whole group, whose name is its handle.
export function handleOf(selection: Selection): Handle | null {
  const { kind, bound } = selection
  if (!bound.length || kind === 'group') return null
  const fixed = bound.every((control) => control.pinned)
  if (kind === 'controls') return { target: SELECTION, text: `${bound.length} bindings`, tip: 'Drag bindings', fixed }
  return { target: { kind: 'control', name: bound[0].control }, text: bound[0].control, tip: 'Drag binding', fixed }
}

// The selected controls, bound or not, that a restore would change (`restorable` of the `bindings` message): the host
// restores every selected control that has a default binding.
export function restoring(selection: Selection, restorable: string[]): ControlState[] {
  const names = new Set(restorable)
  return selection.picked.filter((control) => names.has(control.control))
}

// True when `targets` holds `target`: `unsorted` of the `bindings` message holds the groups a sort would change.
export function holds(targets: Target[], target: Target): boolean {
  return targets.some((held) => held.kind === target.kind && held.name === target.name)
}
