// The overview of the pages: the color of each bound control, page by page, as dots on the grid of the profile.
import { FIXED } from './kinds'
import type { Bound, ControlState } from './protocol'
import { tonesOf } from './tones'

// A dot and the space after it, px.
export const DOT = { width: 3, height: 2, gap: 1.5 }
const UNBOUND = 'rgb(255 255 255 / 0.12)'

export type Dot = { control: string; x: number; y: number; fill: string }

// One map per page from 1 to `pages`: control to `rrggbb`. Bindings of other pages are left out.
export function overview(bindings: Bound[], pages: number): Map<string, string>[] {
  const colors = Array.from({ length: pages }, () => new Map<string, string>())
  for (const bound of bindings) colors[bound.page - 1]?.set(bound.control, bound.color)
  return colors
}

// The dots of every page: one per control that takes a binding, at its row and column, lit in its color there.
export function dotsOf(controls: ControlState[], bindings: Bound[], pages: number): Dot[][] {
  const placed = controls.filter((control) => !FIXED.includes(control.kind))
  return overview(bindings, pages).map((colors) =>
    placed.map((control) => {
      const color = colors.get(control.control)
      return {
        control: control.control,
        x: (control.column - 1) * (DOT.width + DOT.gap),
        y: (control.row - 1) * (DOT.height + DOT.gap),
        fill: color ? tonesOf(color).lit : UNBOUND,
      }
    }),
  )
}
