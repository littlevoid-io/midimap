// The values of the params of a Tweakpane pane (`blades.ts`), through the value of each binding: the one a drag in the
// pane sets. It writes the bound object and redraws the pane itself.
import type { ValueChangeOptions } from '@tweakpane/core'
import type { Entry } from './blades.ts'

// A mapped control has no end of an edit: the change is not the last of one, as during a drag in the pane.
const EDIT: ValueChangeOptions = { forceEmit: false, last: false }

// The value of an entry in the units of its style: the bound object's, also when the app set it.
export function numberOf(entry: Entry): number {
  if ('button' in entry) return 0
  const value = entry.value.binding.target.read()
  return entry.param.style === 'menu' ? entry.items.indexOf(value) : Number(value)
}

// Sets an entry as a user edit does: the pane shows it, the bound object gets it and the `change` handlers are called
// (with `last` false); a slider snaps to its step within its range. A button is clicked.
export function write(entry: Entry, value: number): void {
  if ('button' in entry) {
    if (value > 0) entry.button.click()
  } else if (entry.param.style === 'menu') {
    const index = Math.round(value)
    if (index < 0 || index >= entry.items.length) throw new Error(`${entry.param.id} has no option ${value}`)
    entry.value.setRawValue(entry.items[index], EDIT)
  } else entry.value.setRawValue(entry.param.style === 'toggle' ? value >= 0.5 : value, EDIT)
}
