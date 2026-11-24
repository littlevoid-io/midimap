// Where the controls sit on the panel, on the tracks of `tracks.ts`. Controls with the same `join` form one body: they
// meet SEAM apart and round only the outer corners of the body. A control with a `size` narrower than its tracks sits
// at their end, and the control joined before it reaches to it, also to a `space` (an empty place: drawn as nothing,
// it joins nothing).
import { SPACE } from './kinds'
import type { ControlState } from './protocol'
import { GAP, type Grid } from './tracks'

export type Rect = { x: number; y: number; width: number; height: number }
// Corner radii, clockwise from the top left.
export type Corners = [number, number, number, number]
export type Cornered = Rect & { corners: Corners }
// `gap`: the space before its left edge.
export type Placed = Cornered & { gap: number }

export const SEAM = 2
export const RADIUS = { cell: 10, seam: 3 }

function overlaps(start: number, length: number, otherStart: number, otherLength: number): boolean {
  return otherStart < start + length && start < otherStart + otherLength
}

// The sides of `control` where another control of its join touches it: top, right, bottom, left.
export function joints(control: ControlState, controls: ControlState[]): boolean[] {
  const others = controls.filter((other) => control.join && other.join === control.join && other.kind !== SPACE)
  const sides = [false, false, false, false]
  for (const other of others) {
    const rows = overlaps(control.row, control.height, other.row, other.height)
    const columns = overlaps(control.column, control.width, other.column, other.width)
    sides[0] ||= columns && other.row + other.height === control.row
    sides[1] ||= rows && other.column === control.column + control.width
    sides[2] ||= columns && other.row === control.row + control.height
    sides[3] ||= rows && other.column + other.width === control.column
  }
  return sides
}

// The length of `length` tracks from `start`, with the gaps between them.
function extent(tracks: Grid['columns'], start: number, length: number): number {
  return tracks.offsets[start + length - 1] + tracks.sizes[start + length - 1] - tracks.offsets[start]
}

function corner(one: number, other: number): number {
  return one || other ? RADIUS.seam : RADIUS.cell
}

// The control of the join of `control` that touches its right side.
function after(control: ControlState, controls: ControlState[]): ControlState | undefined {
  return controls.find(
    (other) =>
      control.join &&
      other.join === control.join &&
      other.column === control.column + control.width &&
      overlaps(control.row, control.height, other.row, other.height),
  )
}

// The tracks a control covers: from its row and column over its height and width.
export function span(control: ControlState, layout: Grid): Rect {
  return {
    x: layout.columns.offsets[control.column - 1],
    y: layout.rows.offsets[control.row - 1],
    width: extent(layout.columns, control.column - 1, control.width),
    height: extent(layout.rows, control.row - 1, control.height),
  }
}

// The rectangle and corners of a control: on a joined side it reaches into the gap up to SEAM from its neighbor,
// and the corners on that side are the small ones.
export function place(control: ControlState, controls: ControlState[], layout: Grid): Placed {
  const [top, right, bottom, left] = joints(control, controls).map((joined) => (joined ? (GAP - SEAM) / 2 : 0))
  const covered = span(control, layout)
  const x = covered.x - left
  const width = covered.width + left + right
  const next = after(control, controls)
  const end = next?.size ? place(next, controls, layout).x - SEAM : x + width
  const size = control.size && control.size < end - x ? control.size : end - x
  return {
    x: end - size,
    y: covered.y - top,
    width: size,
    height: covered.height + top + bottom,
    corners: [corner(top, left), corner(top, right), corner(bottom, right), corner(bottom, left)],
    gap: left ? SEAM : GAP,
  }
}

// The insert bar of a drop before a placed control: in the middle of the gap before it, at most 3 px wide.
export function insertBar(placed: Placed): Record<string, string> {
  const width = Math.min(3, placed.gap)
  return { left: `${-(placed.gap + width) / 2}px`, width: `${width}px` }
}

// The CSS of a placed control.
export function boxStyle(placed: Placed): Record<string, string> {
  const { x, y, width, height, corners } = placed
  const borderRadius = corners.map((corner) => `${corner}px`).join(' ')
  return { left: `${x}px`, top: `${y}px`, width: `${width}px`, height: `${height}px`, borderRadius }
}
