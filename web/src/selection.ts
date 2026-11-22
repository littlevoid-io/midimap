// What is selected: nothing, one control, several controls, or a whole group.
import type { ControlState, Target } from './protocol'

export interface Selection {
  // `group`: several selected controls whose bindings are exactly the controls of one group. One selected control
  // stays `control`, also when it is the only control of its group.
  kind: 'none' | 'control' | 'controls' | 'group'
  // The selected controls, in profile order, and those with a binding.
  picked: ControlState[]
  bound: ControlState[]
  // The group every selected binding is in (of the map, or the auto group), and its controls; else null and none.
  group: Target | null
  members: ControlState[]
}

function inGroup(control: ControlState, lead: ControlState | undefined): boolean {
  return Boolean(lead?.group) && control.group === lead?.group && control.auto === lead.auto
}

// The selection of `picked` among `controls`. The control states cover the page shown only: a group is whole when
// its controls on the page shown are selected, whatever it has on other pages.
export function classify(picked: ControlState[], controls: ControlState[]): Selection {
  const bound = picked.filter((control) => control.target)
  const lead = bound.every((control) => inGroup(control, bound[0])) ? bound[0] : undefined
  const members = controls.filter((control) => inGroup(control, lead))
  const group: Target | null = lead && members.length ? { kind: lead.auto ? 'auto' : 'group', name: lead.group } : null
  const found = { picked, bound, group, members }
  if (picked.length < 2) return { kind: picked.length ? 'control' : 'none', ...found }
  // Every selected binding is in the group: as many as it has controls means all of them.
  return { kind: group && bound.length === members.length ? 'group' : 'controls', ...found }
}
