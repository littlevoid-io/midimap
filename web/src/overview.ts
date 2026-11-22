// The overview of the pages: the color of each bound control, page by page.
import type { Bound } from './protocol'

// One map per page from 1 to `pages`: control to `rrggbb`. Bindings of other pages are left out.
export function overview(bindings: Bound[], pages: number): Map<string, string>[] {
  const colors = Array.from({ length: pages }, () => new Map<string, string>())
  for (const bound of bindings) colors[bound.page - 1]?.set(bound.control, bound.color)
  return colors
}
