// The menu of a control in `edit` (right click): the actions a button can take (`state.actions`), by source, and the
// same on the Shift layer (`With Shift`). Another kind and a pinned button show why they take none, as the host
// refuses them (`core/notes.py`).
import { fallsThrough } from './layers'
import type { Assignable, ControlState, Snapshot } from './protocol'

export const BUTTONS = 'Actions can only be assigned to buttons'
export const PINNED = 'Pinned: unpin to change'

// `name`: the part of `target` after the last `:` (the whole target without one), the tooltip of the item.
export interface Choice {
  target: string
  label: string
  name: string
  checked: boolean
}

// The actions of one source; `checked`: one of them is the action of the control.
export interface Section {
  source: string
  choices: Choice[]
  checked: boolean
}

// The actions by source on one layer. `checked`: one of them is the action of the control there. `clearable`: the
// control has a binding there.
export interface Actions {
  sections: Section[]
  checked: boolean
  clearable: boolean
}

// `refusal`: why the control takes no action ('' for none). `shown`: on the layer shown; `shift`: on the Shift layer.
export interface Menu {
  refusal: string
  shown: Actions
  shift: Actions
}

// The actions by source, in the order of the host; `current` is checked.
function sectionsOf(actions: Assignable[], current: string): Section[] {
  const sources = [...new Set(actions.map((action) => action.source))]
  return sources.map((source) => {
    const choices = actions
      .filter((action) => action.source === source)
      .map(({ target, label }) => {
        const name = target.slice(target.lastIndexOf(':') + 1)
        return { target, label, name, checked: target === current }
      })
    return { source, choices, checked: choices.some((choice) => choice.checked) }
  })
}

function actionsOf(actions: Assignable[], current: string): Actions {
  const sections = sectionsOf(actions, current)
  return { sections, checked: sections.some((section) => section.checked), clearable: Boolean(current) }
}

// The menu of `control` with the state `snapshot`; its Shift action comes from `snapshot.shifts`.
export function menuOf(snapshot: Pick<Snapshot, 'actions' | 'layer' | 'shifts'>, control: ControlState): Menu {
  const own = control.target && !fallsThrough(control, snapshot.layer) ? control.target : ''
  const refusal = control.kind !== 'button' ? BUTTONS : control.pinned ? PINNED : ''
  const none = actionsOf([], '')
  if (refusal) return { refusal, shown: none, shift: none }
  const shifted = snapshot.shifts[control.control] ?? ''
  return { refusal, shown: actionsOf(snapshot.actions, own), shift: actionsOf(snapshot.actions, shifted) }
}
