// The menu of a control in `edit` (right click): the actions a button can take (`state.actions`), by source, and the
// same on the Shift layer (`With Shift`). Another kind and a pinned button show why they take none, as the host
// refuses them (`core/notes.py`).
import { fallsThrough } from './layers'
import type { Assignable, ControlState, Snapshot } from './protocol'

export const BUTTONS = 'Actions can only be assigned to buttons'
export const PINNED = 'Pinned: unpin to change'

export interface Choice {
  target: string
  label: string
  checked: boolean
}

// The actions of one source; `checked`: one of them is the action of the control.
export interface Section {
  source: string
  choices: Choice[]
  checked: boolean
}

// `refusal`: why the control takes no action ('' for none). `clearable`: it has a binding of the layer shown.
export interface Menu {
  refusal: string
  sections: Section[]
  shift: Section[]
  clearable: boolean
}

// The actions by source, in the order of the host; `current` is checked.
function sectionsOf(actions: Assignable[], current: string): Section[] {
  const sources = [...new Set(actions.map((action) => action.source))]
  return sources.map((source) => {
    const choices = actions
      .filter((action) => action.source === source)
      .map(({ target, label }) => ({ target, label, checked: target === current }))
    return { source, choices, checked: choices.some((choice) => choice.checked) }
  })
}

// The menu of `control` with the state `snapshot`. The Shift bindings are not in the state: no Shift action is checked.
export function menuOf(snapshot: Pick<Snapshot, 'actions' | 'layer'>, control: ControlState): Menu {
  const own = control.target && !fallsThrough(control, snapshot.layer) ? control.target : ''
  const refusal = control.kind !== 'button' ? BUTTONS : control.pinned ? PINNED : ''
  if (refusal) return { refusal, sections: [], shift: [], clearable: false }
  const sections = sectionsOf(snapshot.actions, own)
  return { refusal, sections, shift: sectionsOf(snapshot.actions, ''), clearable: Boolean(own) }
}
