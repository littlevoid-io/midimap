// The outline of a set of grid cells: one closed loop around every patch of cells that share an edge, and its path
// with rounded corners.

// A cell of the grid, counted from 1.
export type Spot = { row: number; column: number }
// A point: a corner of the lattice of the grid (columns and rows from its top left), or pixels.
export type Point = { x: number; y: number }

// The edges of a cell, clockwise from its top left corner: where one starts and ends, and the cell across it.
const SIDES = [
  { from: { x: 0, y: 0 }, to: { x: 1, y: 0 }, across: { x: 0, y: -1 } },
  { from: { x: 1, y: 0 }, to: { x: 1, y: 1 }, across: { x: 1, y: 0 } },
  { from: { x: 1, y: 1 }, to: { x: 0, y: 1 }, across: { x: 0, y: 1 } },
  { from: { x: 0, y: 1 }, to: { x: 0, y: 0 }, across: { x: -1, y: 0 } },
]

function key(point: Point): string {
  return `${point.x},${point.y}`
}

function add(first: Point, second: Point): Point {
  return { x: first.x + second.x, y: first.y + second.y }
}

// The edges no two cells share, by the corner they start at: where each one ends.
function boundary(spots: Spot[]): Map<string, Point[]> {
  const cells = spots.map((spot) => ({ x: spot.column - 1, y: spot.row - 1 }))
  const filled = new Set(cells.map(key))
  const edges = new Map<string, Point[]>()
  for (const cell of cells) {
    for (const side of SIDES.filter((side) => !filled.has(key(add(cell, side.across))))) {
      const from = key(add(cell, side.from))
      edges.set(from, [...(edges.get(from) ?? []), add(cell, side.to)])
    }
  }
  return edges
}

// Takes the edge to go on with at the corner `at`, reached from `from`, out of `ends`. Where two cells touch only
// at this corner there are two: the one that turns right stays with the cell the loop runs around, so each of
// them gets a loop of its own.
function take(ends: Point[], from: Point, at: Point): Point | undefined {
  const right = { x: at.x - (at.y - from.y), y: at.y + (at.x - from.x) }
  const index = ends.findIndex((end) => key(end) === key(right))
  return ends.splice(Math.max(index, 0), 1)[0]
}

// One closed loop from `start`: its edges are taken out of `edges`.
function walk(edges: Map<string, Point[]>, start: Point): Point[] {
  const loop = [start]
  let next = edges.get(key(start))?.pop()
  while (next && key(next) !== key(start)) {
    const from = loop[loop.length - 1]
    loop.push(next)
    next = take(edges.get(key(next)) ?? [], from, next)
  }
  return loop
}

// The points of a loop where it turns.
function turns(loop: Point[]): Point[] {
  return loop.filter((point, index) => {
    const before = loop[(index + loop.length - 1) % loop.length]
    const after = loop[(index + 1) % loop.length]
    return (point.x - before.x) * (after.y - point.y) !== (point.y - before.y) * (after.x - point.x)
  })
}

// The loops around `spots`, each as its corners on the lattice, clockwise.
export function loops(spots: Spot[]): Point[][] {
  const edges = boundary(spots)
  const found: Point[][] = []
  for (const [start, ends] of edges) {
    const [x, y] = start.split(',').map(Number)
    while (ends.length) found.push(turns(walk(edges, { x, y })))
  }
  return found
}

// True where a clockwise loop turns right at `point` (from `before` to `after`): an outer corner.
export function convex(before: Point, point: Point, after: Point): boolean {
  return (point.x - before.x) * (after.y - point.y) - (point.y - before.y) * (after.x - point.x) > 0
}

// The radius that fits at a corner: at most half of each edge to it.
function fitted(before: Point, point: Point, after: Point, radius: number): number {
  const edges = [Math.hypot(point.x - before.x, point.y - before.y), Math.hypot(after.x - point.x, after.y - point.y)]
  return Math.min(radius, ...edges.map((edge) => edge / 2))
}

function toward(from: Point, to: Point, distance: number): Point {
  const length = Math.hypot(to.x - from.x, to.y - from.y)
  return { x: from.x + ((to.x - from.x) * distance) / length, y: from.y + ((to.y - from.y) * distance) / length }
}

// The SVG path of a clockwise loop through `points`, each corner rounded by a circle of its radius in `radii`; open
// (no edge from the last point back to the first) unless `closed`.
export function roundedPath(points: Point[], radii: number[], closed = true): string {
  const parts = points.map((point, index) => {
    const before = points[(index + points.length - 1) % points.length]
    const after = points[(index + 1) % points.length]
    const radius = fitted(before, point, after, radii[index])
    const start = toward(point, before, radius)
    const end = toward(point, after, radius)
    const sweep = convex(before, point, after) ? 1 : 0
    return `${index ? 'L' : 'M'}${start.x} ${start.y}A${radius} ${radius} 0 0 ${sweep} ${end.x} ${end.y}`
  })
  return `${parts.join('')}${closed ? 'Z' : ''}`
}
