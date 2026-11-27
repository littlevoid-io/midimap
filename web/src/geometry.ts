// Where the controls sit on the panel, on the tracks of `tracks.ts`. Controls with the same `join` form one body: they
// meet SEAM apart and round only the outer corners of the body. A run of them in a row is equally wide over it. A
// control with a `size` narrower than its tracks sits at their end, and the control joined before it reaches to it,
// also to a `space` (an empty place: drawn as nothing, it joins nothing).
import { SPACE } from './kinds'
import type { ControlState } from './protocol'
import { run } from './runs'
import { GAP, type Grid, type Tracks } from './tracks'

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
function extent(tracks: Tracks, start: number, length: number): number {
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

// The left edge and width of `control`: an equal share of the columns of its run, `seam` apart.
function share(control: ControlState, controls: ControlState[], columns: Tracks, seam: number): [number, number] {
  const members = run(control, controls)
  const [first, last] = [members[0], members[members.length - 1]]
  const covered = extent(columns, first.column - 1, last.column + last.width - first.column)
  const width = (covered - seam * (members.length - 1)) / members.length
  return [columns.offsets[first.column - 1] + members.indexOf(control) * (width + seam), width]
}

// The top edge and height of `control`: over its rows.
function down(control: ControlState, rows: Tracks): [number, number] {
  return [rows.offsets[control.row - 1], extent(rows, control.row - 1, control.height)]
}

// Where a control sits on the tracks: over its rows, and over its share of the columns of its run, their gap apart.
export function span(control: ControlState, controls: ControlState[], layout: Grid): Rect {
  const [x, width] = share(control, controls, layout.columns, layout.columns.gap)
  const [y, height] = down(control, layout.rows)
  return { x, y, width, height }
}

// `start` and `length` with both ends on whole pixels.
function whole([start, length]: [number, number]): [number, number] {
  const first = Math.round(start)
  return [first, Math.round(start + length) - first]
}

// The left edge and width of a placed control: in a run its share SEAM apart, which already reaches the seams; alone,
// its tracks, reaching `left` and `right` into joined gaps.
function across(control: ControlState, controls: ControlState[], columns: Tracks, [left, right]: number[]) {
  const [x, width] = whole(share(control, controls, columns, SEAM))
  if (run(control, controls).length > 1) return [x, width]
  return [x - left, width + left + right]
}

// The rectangle and corners of a control, on whole pixels: on a joined side it reaches into the gap up to SEAM from
// its neighbor, and the corners on that side are the small ones.
export function place(control: ControlState, controls: ControlState[], layout: Grid): Placed {
  const [top, right, bottom, left] = joints(control, controls).map((joined) => (joined ? (GAP - SEAM) / 2 : 0))
  const [x, width] = across(control, controls, layout.columns, [left, right])
  const [y, height] = whole(down(control, layout.rows))
  const next = after(control, controls)
  const end = next?.size ? place(next, controls, layout).x - SEAM : x + width
  const size = control.size && control.size < end - x ? control.size : end - x
  return {
    x: end - size,
    y: y - top,
    width: size,
    height: height + top + bottom,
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
