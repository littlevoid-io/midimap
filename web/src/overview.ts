// The overview of the pages: the color of each bound control, page by page, as marks on the grid of the profile.
import { span, type Rect } from './geometry'
import { FIXED } from './kinds'
import type { Bound, ControlState } from './protocol'
import { tonesOf } from './tones'
import type { Grid, Tracks } from './tracks'

// One cell of the grid and the space after it, px: a control of one row and column is a 3 by 2 mark.
const CELL = { width: 3, height: 2, gap: 1.5 }
const UNBOUND = 'rgb(255 255 255 / 0.12)'

export type Dot = Rect & { control: string; fill: string }

// One map per page from 1 to `pages`: control to `rrggbb`. Bindings of other pages are left out.
export function overview(bindings: Bound[], pages: number): Map<string, string>[] {
  const colors = Array.from({ length: pages }, () => new Map<string, string>())
  for (const bound of bindings) colors[bound.page - 1]?.set(bound.control, bound.color)
  return colors
}

// `count` tracks of one size, CELL.gap apart.
function even(count: number, size: number): Tracks {
  const sizes = Array.from({ length: count }, () => size)
  return { sizes, offsets: sizes.map((_, index) => index * (size + CELL.gap)), gap: CELL.gap }
}

// The grid of the thumbnails: every row and column one cell, so a control covers as many cells as it spans (a run of
// joined controls in equal shares, as on the panel).
function cells(controls: ControlState[]): Grid {
  const columns = Math.max(1, ...controls.map((control) => control.column + control.width - 1))
  const rows = Math.max(1, ...controls.map((control) => control.row + control.height - 1))
  return { columns: even(columns, CELL.width), rows: even(rows, CELL.height) }
}

// The marks of every page: one per control that takes a binding, over the cells it spans, lit in its color there.
export function dotsOf(controls: ControlState[], bindings: Bound[], pages: number): Dot[][] {
  const placed = controls.filter((control) => !FIXED.includes(control.kind))
  const layout = cells(placed)
  return overview(bindings, pages).map((colors) =>
    placed.map((control) => {
      const color = colors.get(control.control)
      return { control: control.control, ...span(control, placed, layout), fill: color ? tonesOf(color).lit : UNBOUND }
    }),
  )
}
