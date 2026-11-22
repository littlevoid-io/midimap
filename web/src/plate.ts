// The plate of what is selected: the union of its cells, OUTSET around them, with the tab growing out of its top edge
// at the first cell. Each patch of touching cells gets its own loop. Corners nest: a plate corner is the corner of
// its cell plus OUTSET; the tab has TAB.radius above its foot, and a concave corner (the foot of the tab, where the
// plate turns inward) is CONCAVE.
import type { Cornered, Rect } from './geometry'
import { convex, loops, roundedPath, type Point } from './outline'

export const OUTSET = 4
export const TAB = { height: 30, radius: 9 }
const CONCAVE = 8
const NEAR = 0.5

export type Enclosure = { tab: Rect; foot: number; loops: Point[][]; radii: number[][] }

function unique(values: number[]): number[] {
  return [...new Set(values)].sort((first, second) => first - second)
}

// The loops around the union of `rects`, in pixels: the rects are cut into the cells of a lattice of their edges.
export function union(rects: Rect[]): Point[][] {
  const xs = unique(rects.flatMap((rect) => [rect.x, rect.x + rect.width]))
  const ys = unique(rects.flatMap((rect) => [rect.y, rect.y + rect.height]))
  const spots = new Map<string, { row: number; column: number }>()
  for (const rect of rects) {
    const columns = xs.slice(0, -1).flatMap((x, i) => (x >= rect.x && xs[i + 1] <= rect.x + rect.width ? [i] : []))
    const rows = ys.slice(0, -1).flatMap((y, j) => (y >= rect.y && ys[j + 1] <= rect.y + rect.height ? [j] : []))
    for (const i of columns) for (const j of rows) spots.set(`${i},${j}`, { row: j + 1, column: i + 1 })
  }
  return loops([...spots.values()]).map((loop) => loop.map((point) => ({ x: xs[point.x], y: ys[point.y] })))
}

export function outset(cell: Cornered): Cornered {
  const { x, y, width, height, corners } = cell
  const grown = corners.map((corner) => corner + OUTSET) as Cornered['corners']
  return { x: x - OUTSET, y: y - OUTSET, width: width + 2 * OUTSET, height: height + 2 * OUTSET, corners: grown }
}

// The radius of a corner of a plate rect at `point`; undefined when none of `rects` has a corner there.
function cornerOf(rects: Cornered[], point: Point): number | undefined {
  for (const rect of rects) {
    const left = Math.abs(point.x - rect.x) < NEAR
    const right = Math.abs(point.x - rect.x - rect.width) < NEAR
    const top = Math.abs(point.y - rect.y) < NEAR
    const bottom = Math.abs(point.y - rect.y - rect.height) < NEAR
    const index = [top && left, top && right, bottom && right, bottom && left].indexOf(true)
    if (index >= 0) return rect.corners[index]
  }
  return undefined
}

function radiiOf(loop: Point[], rects: Cornered[], foot: number): number[] {
  return loop.map((point, index) => {
    const before = loop[(index + loop.length - 1) % loop.length]
    const after = loop[(index + 1) % loop.length]
    if (!convex(before, point, after)) return CONCAVE
    return point.y < foot - NEAR ? TAB.radius : (cornerOf(rects, point) ?? TAB.radius)
  })
}

// The plate of `cells` (the first one carries the tab) with a tab `width` wide. The tab grows to the right; where it
// would pass `limit`, it ends at the right edge of the plate of the first cell instead.
export function enclose(cells: Cornered[], width: number, limit: number): Enclosure {
  const plates = cells.map(outset)
  const first = plates[0]
  const foot = first.y
  const x = first.x + width > limit ? first.x + first.width - width : first.x
  const tab = { x, y: foot - TAB.height, width, height: TAB.height }
  const found = union([...plates, tab])
  return { tab, foot, loops: found, radii: found.map((loop) => radiiOf(loop, plates, foot)) }
}

// The path of an enclosure, moved down by `down` pixels.
export function platePath(enclosure: Enclosure, down = 0): string {
  return enclosure.loops
    .map((loop, index) =>
      roundedPath(
        loop.map((point) => ({ x: point.x, y: point.y + down })),
        enclosure.radii[index],
      ),
    )
    .join(' ')
}
