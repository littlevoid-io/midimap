// The plate of what is selected: the union of its cells, OUTSET around them, with the tab growing out of its top edge
// at the first cell. Each patch of touching cells gets its own loop. Corners nest: a plate corner is the corner of
// its cell plus OUTSET, on every island; the tab has TAB.radius where no cell has a corner, and a concave corner (the
// foot of the tab, where the plate turns inward) is CONCAVE.
import type { Cornered, Corners, Rect } from './geometry'
import { convex, loops, roundedPath, type Point } from './outline'

export const OUTSET = 4
export const TAB = { height: 30, radius: 9 }
const CONCAVE = 8
const NEAR = 0.5
// The space between the group tab and the buttons of a control tab beside it.
const SIDE = 2

export type Enclosure = { tab: Rect; foot: number; plates: Cornered[]; loops: Point[][]; radii: number[][] }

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

function radiiOf(loop: Point[], rects: Cornered[]): number[] {
  return loop.map((point, index) => {
    const before = loop[(index + loop.length - 1) % loop.length]
    const after = loop[(index + 1) % loop.length]
    if (!convex(before, point, after)) return CONCAVE
    return cornerOf(rects, point) ?? TAB.radius
  })
}

// The plate of `cells` (the first one carries the tab: `carrier`) with a tab `width` wide. The tab grows to the right;
// where it would pass `limit`, it ends at the right edge of the plate of the first cell instead.
export function enclose(cells: Cornered[], width: number, limit: number): Enclosure {
  const plates = cells.map(outset)
  const first = plates[0]
  const foot = first.y
  const x = first.x + width > limit ? first.x + first.width - width : first.x
  const tab = { x, y: foot - TAB.height, width, height: TAB.height }
  const found = union([...plates, tab])
  return { tab, foot, plates, loops: found, radii: found.map((loop) => radiiOf(loop, plates)) }
}

// The part of the plate above its foot that belongs to the tab: the tab and the concave corner right of its foot (the
// cell that carries the tab is the top left one of its island: nothing of the island lies left of it at the foot).
// Other islands in the row above stay out of it.
export function tabArea(enclosure: Pick<Enclosure, 'tab' | 'foot'>): Rect {
  const { tab, foot } = enclosure
  return { x: tab.x, y: tab.y, width: tab.width + CONCAVE, height: foot - tab.y }
}

// The tab of one control of a group: its `buttons`, `width` wide, beside the group tab (right of it, left where they
// would pass `limit`), and the `tab` around them, as tall as the group tab. The tab reaches TAB.radius under the group
// tab: its top edge runs on to the rounded corner of the group tab. `corners`: its radii, clockwise from the top left.
// Under the group tab: square. Outer top: TAB.radius. Outer bottom: square over the straight top edge of a plate (the
// tab ends at it), else TAB.radius, the bottom edge running on to the group tab.
export type ControlTab = { buttons: Rect; tab: Rect; corners: Corners }

function onPlate(plates: Cornered[], x: number, foot: number): boolean {
  return plates.some(
    (plate) =>
      Math.abs(plate.y - foot) < NEAR &&
      x > plate.x + plate.corners[0] - NEAR &&
      x < plate.x + plate.width - plate.corners[1] + NEAR,
  )
}

export function controlTab(enclosure: Pick<Enclosure, 'tab' | 'plates'>, width: number, limit: number): ControlTab {
  const group = enclosure.tab
  const beside = group.x + group.width + SIDE
  const right = beside + width <= limit
  const x = right ? beside : group.x - width - SIDE
  const inner = right ? group.x + group.width - TAB.radius : group.x + TAB.radius
  const left = Math.min(x, inner)
  const tab = { x: left, y: group.y, width: Math.max(x + width, inner) - left, height: group.height }
  const bottom = onPlate(enclosure.plates, right ? x + width : x, group.y + group.height) ? 0 : TAB.radius
  const corners: Corners = right ? [0, TAB.radius, bottom, 0] : [TAB.radius, 0, 0, bottom]
  return { buttons: { x, y: group.y, width, height: group.height }, tab, corners }
}

const ORIGIN = { x: 0, y: 0 }

function moved(points: Point[], by: Point): Point[] {
  return points.map((point) => ({ x: point.x + by.x, y: point.y + by.y }))
}

// The path of an enclosure, moved by `by`.
export function platePath(enclosure: Pick<Enclosure, 'loops' | 'radii'>, by = ORIGIN): string {
  return enclosure.loops.map((loop, index) => roundedPath(moved(loop, by), enclosure.radii[index])).join(' ')
}

type Drawn = { by?: Point; inset?: number }

// The path of a control tab, moved by `by` and `inset` pixels inside its edge.
export function tabPath(found: Pick<ControlTab, 'tab' | 'corners'>, { by = ORIGIN, inset = 0 }: Drawn = {}): string {
  const { x, y, width, height } = found.tab
  const [left, right, top, bottom] = [x + inset, x + width - inset, y + inset, y + height - inset]
  const points = [
    { x: left, y: top },
    { x: right, y: top },
    { x: right, y: bottom },
    { x: left, y: bottom },
  ]
  const radii = found.corners.map((corner) => Math.max(corner - inset, 0))
  return roundedPath(moved(points, by), radii)
}
