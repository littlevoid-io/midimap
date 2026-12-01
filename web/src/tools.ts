// What the tab bar offers for the selection: the one place that decides which actions would change something on the
// layer shown; every part of the bar reads it. A binding that falls through from layer 1 (`fallsThrough`) is not on
// the layer shown: no edit changes it there, but its value can be reset to the preset.
import { shaped } from './curves'
import { fallsThrough } from './layers'
import type { ControlState, Target } from './protocol'
import { holds, parametersOf, type Selection } from './selection'

// What the host tells about the selection, and the layer shown.
export interface Context {
  shown: number
  // The selected controls a restore would change (`restorable` of the `bindings` message).
  restorable: ControlState[]
  // The groups a sort would change, and those whose pin does not fit.
  unsorted: Target[]
  unpinnable: Target[]
}

// The group part of the bar. `pinned`: every control of the group is pinned; `pinBlocked`: its pin does not fit
// (the button is muted and a click says why).
export interface GroupTools {
  target: Target
  pinned: boolean
  pinBlocked: boolean
  sort: boolean
  reset: boolean
}

export interface Tools {
  // The group of the selection while it is on the layer shown; null: no group part.
  group: GroupTools | null
  // The selected bindings of the map on the layer shown, without auto rows: what group, color and pin change.
  manual: ControlState[]
  // Those of `manual` whose value a curve shapes: what the curve menu changes.
  curving: ControlState[]
  ungroup: boolean
  // The group the group button adds `manual` to: they hold bindings of this group and of none. null: a new group.
  join: string | null
  // A selected value differs from the preset.
  reset: boolean
  restore: boolean
  // A selected binding is on the layer shown.
  clear: boolean
  // What the parameters button opens; null: no button.
  parameters: Target | null
}

export function toolsOf(selection: Selection, context: Context): Tools {
  const live = selection.bound.filter((control) => !fallsThrough(control, context.shown))
  const manual = live.filter((control) => !control.auto)
  return {
    group: groupOf(selection, context),
    manual,
    curving: manual.filter(shaped),
    ungroup: manual.some((control) => control.group),
    join: joinOf(manual),
    reset: selection.bound.some((control) => control.changed),
    restore: context.restorable.length > 0,
    clear: live.length > 0,
    parameters: live.some((control) => control.type !== 'action') ? parametersOf(selection) : null,
  }
}

function joinOf(manual: ControlState[]): string | null {
  const groups = new Set(manual.map((control) => control.group).filter(Boolean))
  const loose = manual.some((control) => !control.group)
  return groups.size === 1 && loose ? ([...groups][0] ?? null) : null
}

// The group part: none for a group that falls through from layer 1 (the auto group too, on another layer).
function groupOf(selection: Selection, context: Context): GroupTools | null {
  const { group: target, members } = selection
  if (!target || members.some((control) => fallsThrough(control, context.shown))) return null
  const pinned = target.kind === 'group' && members.every((control) => control.pinned)
  const sort = holds(context.unsorted, target)
  const reset = members.some((control) => control.changed)
  return { target, pinned, pinBlocked: !pinned && holds(context.unpinnable, target), sort, reset }
}
