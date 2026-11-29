// The rows and columns of the panel. The profile gives each control a row, a column and a span; every track takes the
// natural size of what it holds (a control that spans several tracks raises the smallest of them), and the
// tracks are scaled to the panel. A run of joined controls (`runs.ts`) is one body on the tracks; the controls of one
// join and kind are equally tall.
import type { ControlState } from './protocol'
import { run } from './runs'

type Size = { width: number; height: number }
type Span = { start: number; length: number; size: number }

export const GAP = 8
// Natural sizes of a control by kind, px. A fader spans the rows of four buttons.
const NATURAL: Record<string, Size> = {
  encoder: { width: 108, height: 56 },
  fader: { width: 108, height: 238 },
  button: { width: 72, height: 40 },
  display: { width: 72, height: 56 },
  fixed: { width: 72, height: 40 },
}

// The size the smallest of `tracks` are raised to so that together they hold `lacking` more.
export function level(tracks: number[], lacking: number): number {
  const sorted = [...tracks].sort((first, second) => first - second)
  let rest = lacking
  for (let index = 1; index < sorted.length; index++) {
    const step = (sorted[index] - sorted[index - 1]) * index
    if (step >= rest) return sorted[index - 1] + rest / index
    rest -= step
  }
  return sorted[sorted.length - 1] + rest / sorted.length
}

// Sizes of `count` tracks from the spans placed on them: one-track spans first, then each wider span raises the
// smallest tracks under it to one size (`level`) until it fits: the rows of half-height buttons beside a fader
// come out as tall as each other.
export function trackSizes(spans: Span[], count: number): number[] {
  const sizes = Array.from({ length: count }, () => 0)
  const ordered = [...spans].sort((first, second) => first.length - second.length)
  for (const { start, length, size } of ordered) {
    const tracks = sizes.slice(start, start + length)
    const lacking = size - (tracks.reduce((sum, track) => sum + track, 0) + GAP * (length - 1))
    if (lacking <= 0) continue
    const top = level(tracks, lacking)
    tracks.forEach((track, offset) => (sizes[start + offset] = Math.max(track, top)))
  }
  return sizes
}

// The tracks of one axis: the offset and size of each, and the gap between them.
export type Tracks = { offsets: number[]; sizes: number[]; gap: number }

// Natural sizes scaled to fill `length` with gaps between them, unrounded (`place` rounds the edges of a control).
export function scaled(sizes: number[], length: number): Tracks {
  const total = sizes.reduce((sum, size) => sum + size, 0)
  const free = length - GAP * (sizes.length - 1)
  const ends = sizes.map((_, index) => (free * sizes.slice(0, index + 1).reduce((a, b) => a + b, 0)) / total)
  const exact = ends.map((end, index) => end - (ends[index - 1] ?? 0))
  return { sizes: exact, offsets: exact.map((_, index) => (ends[index - 1] ?? 0) + GAP * index), gap: GAP }
}

function natural(control: ControlState): Size {
  return NATURAL[control.kind] ?? NATURAL.button
}

// The span of the run of `control` across the columns: the natural widths of its controls side by side.
function across(control: ControlState, controls: ControlState[]): Span {
  const members = run(control, controls)
  const [first, last] = [members[0], members[members.length - 1]]
  const widths = members.reduce((sum, member) => sum + natural(member).width, 0)
  return {
    start: first.column - 1,
    length: last.column + last.width - first.column,
    size: widths + GAP * (members.length - 1),
  }
}

// The block of `control`: its join and kind; none without a join.
function block(control: ControlState): string {
  return control.join && `${control.join}:${control.kind}`
}

// The length of the tracks of `span` in `sizes`, with the gaps between them.
function reach(sizes: number[], { start, length }: Span): number {
  return sizes.slice(start, start + length).reduce((sum, size) => sum + size, GAP * (length - 1))
}

// Sizes of `count` rows: the natural heights first, then each control of a block of one join and kind (the pads of
// the MPD218, some of them spanning two rows) raised to the tallest of its block, so the block is equally tall.
function rowSizes(controls: ControlState[], count: number): number[] {
  const down = controls.map((control) => ({
    start: control.row - 1,
    length: control.height,
    size: natural(control).height,
  }))
  const sizes = trackSizes(down, count)
  const tallest = new Map<string, number>()
  for (const [i, control] of controls.entries())
    tallest.set(block(control), Math.max(tallest.get(block(control)) ?? 0, reach(sizes, down[i])))
  const raised = down.map((span, i) =>
    block(controls[i]) ? { ...span, size: tallest.get(block(controls[i]))! } : span,
  )
  return trackSizes(raised, count)
}

// The rows and columns of the panel, scaled to `bounds`.
export function grid(controls: ControlState[], bounds: Size) {
  const columns = Math.max(1, ...controls.map((control) => control.column + control.width - 1))
  const rows = Math.max(1, ...controls.map((control) => control.row + control.height - 1))
  return {
    columns: scaled(
      trackSizes(
        controls.map((control) => across(control, controls)),
        columns,
      ),
      bounds.width,
    ),
    rows: scaled(rowSizes(controls, rows), bounds.height),
  }
}

export type Grid = ReturnType<typeof grid>
