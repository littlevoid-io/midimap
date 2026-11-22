// Where the controls sit on the map. The profile gives each a row, a column and a span; every track takes the
// natural size of what it holds (a control that spans several tracks spreads what it lacks over them), and the
// tracks are scaled to the map. Controls with the same `join` form one body: they meet SEAM apart and round only the
// outer corners of the body. A control with a `size` narrower than its tracks sits at their end, and the control
// joined before it reaches to it, also to a `space` (an empty place: drawn as nothing, it joins nothing).
import { SPACE } from './kinds'
import type { ControlState } from './protocol'

export type Rect = { x: number; y: number; width: number; height: number }
// Corner radii, clockwise from the top left.
export type Corners = [number, number, number, number]
export type Cornered = Rect & { corners: Corners }
// `gap`: the space before its left edge.
export type Placed = Cornered & { gap: number }
type Size = { width: number; height: number }
type Span = { start: number; length: number; size: number }

export const GAP = 8
export const SEAM = 2
export const RADIUS = { cell: 10, seam: 3 }
// Natural sizes of a control by kind, px. A fader spans the rows of four buttons.
const NATURAL: Record<string, Size> = {
  encoder: { width: 108, height: 56 },
  fader: { width: 108, height: 238 },
  button: { width: 72, height: 40 },
  display: { width: 72, height: 56 },
  fixed: { width: 72, height: 40 },
}

// Sizes of `count` tracks from the spans placed on them: one-track spans first, then each wider span spreads what
// the tracks under it lack equally over them.
export function trackSizes(spans: Span[], count: number): number[] {
  const sizes = Array.from({ length: count }, () => 0)
  const ordered = [...spans].sort((first, second) => first.length - second.length)
  for (const { start, length, size } of ordered) {
    const tracks = sizes.slice(start, start + length)
    const lacking = size - (tracks.reduce((sum, track) => sum + track, 0) + GAP * (length - 1))
    if (lacking > 0) tracks.forEach((track, offset) => (sizes[start + offset] = track + lacking / length))
  }
  return sizes
}

// Natural sizes scaled to fill `length` with gaps between them, in whole pixels; the offset of each track.
export function scaled(sizes: number[], length: number): { offsets: number[]; sizes: number[] } {
  const total = sizes.reduce((sum, size) => sum + size, 0)
  const free = length - GAP * (sizes.length - 1)
  const ends = sizes.map((_, index) =>
    Math.round((free * sizes.slice(0, index + 1).reduce((a, b) => a + b, 0)) / total),
  )
  const whole = ends.map((end, index) => end - (ends[index - 1] ?? 0))
  return { sizes: whole, offsets: whole.map((_, index) => (ends[index - 1] ?? 0) + GAP * index) }
}

function natural(control: ControlState): Size {
  return NATURAL[control.kind] ?? NATURAL.button
}

// The rows and columns of the map, scaled to `bounds`.
export function grid(controls: ControlState[], bounds: Size) {
  const columns = Math.max(1, ...controls.map((control) => control.column + control.width - 1))
  const rows = Math.max(1, ...controls.map((control) => control.row + control.height - 1))
  const across = controls.map((control) => ({
    start: control.column - 1,
    length: control.width,
    size: natural(control).width,
  }))
  const down = controls.map((control) => ({
    start: control.row - 1,
    length: control.height,
    size: natural(control).height,
  }))
  return {
    columns: scaled(trackSizes(across, columns), bounds.width),
    rows: scaled(trackSizes(down, rows), bounds.height),
  }
}

export type Grid = ReturnType<typeof grid>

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

// The rectangle and corners of a control: on a joined side it reaches into the gap up to SEAM from its neighbor,
// and the corners on that side are the small ones.
export function place(control: ControlState, controls: ControlState[], layout: Grid): Placed {
  const [top, right, bottom, left] = joints(control, controls).map((joined) => (joined ? (GAP - SEAM) / 2 : 0))
  const x = layout.columns.offsets[control.column - 1] - left
  const width = extent(layout.columns, control.column - 1, control.width) + left + right
  const next = after(control, controls)
  const end = next?.size ? place(next, controls, layout).x - SEAM : x + width
  const size = control.size && control.size < end - x ? control.size : end - x
  return {
    x: end - size,
    y: layout.rows.offsets[control.row - 1] - top,
    width: size,
    height: extent(layout.rows, control.row - 1, control.height) + top + bottom,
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
