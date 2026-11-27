// Runs: controls of one join on one row and height that follow each other column by column. A run is one body on the
// tracks (`tracks.ts`), and its controls are equally wide over it (`geometry.ts`), whatever their `width`.
import type { ControlState } from './protocol'

// The control of `row` that touches the right side of `control` (`side` 1) or its left side (-1).
function beside(control: ControlState, row: ControlState[], side: 1 | -1): ControlState | undefined {
  return row.find((other) =>
    side > 0 ? other.column === control.column + control.width : other.column + other.width === control.column,
  )
}

// The run of `control`, from the left: the controls of its join on its row and height that follow each other column
// by column. Only `control` when it has no join or one control of the run has a `size`.
export function run(control: ControlState, controls: ControlState[]): ControlState[] {
  if (!control.join) return [control]
  const row = controls.filter(
    (other) => other.join === control.join && other.row === control.row && other.height === control.height,
  )
  const members = [control]
  for (let next = beside(control, row, 1); next; next = beside(next, row, 1)) members.push(next)
  for (let previous = beside(control, row, -1); previous; previous = beside(previous, row, -1))
    members.unshift(previous)
  return members.some((member) => member.size) ? [control] : members
}
