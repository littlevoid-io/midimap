// The rows and columns of the panel. The profile gives each control a row, a column and a span; every track takes the
// natural size of what it holds (a control that spans several tracks spreads what it lacks over them), and the
// tracks are scaled to the panel.
import type { ControlState } from './protocol'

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

// The rows and columns of the panel, scaled to `bounds`.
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
