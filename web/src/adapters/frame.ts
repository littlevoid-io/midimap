// Where the adapters draw what a drag would carry (`overlay.ts`), in the look of the panel: the outline of the element,
// OUTSET around it like the plate of a selection (`../plate.ts`), and the tab of its handle grown out of the outline at
// the bar (a row, a folder header), one shape with it. The tab sits outside the left edge; where it would leave the
// bounds, outside the right edge, else inside the left edge. Corners: RADIUS outside, CONCAVE at the foot of the tab.
import type { Corners, Rect } from '../geometry'
import { convex, roundedPath, type Point } from '../outline'
import { union } from '../plate'

const OUTSET = 2
const RADIUS = 6
const CONCAVE = 4
export const TAB = { width: 18, height: 24 }

export type Side = 'left' | 'right' | 'inside'

export interface Frame {
  side: Side
  // The outline (OUTSET around the element, cut to where it shows) and the tab: the hover area of the element.
  box: Rect
  tab: Rect
  // The path of the outline and the tab, one shape.
  outline: string
  // The path of the tab alone: its edge at rest.
  edge: string
  // Where the glass of the tab lies, and its shape there (even-odd): the tab with the corners at its foot.
  glass: Rect
  clip: string
}

type Paths = Pick<Frame, 'outline' | 'edge' | 'clip'>

const ORIGIN = { x: 0, y: 0 }
const ROUND: Corners = [RADIUS, RADIUS, RADIUS, RADIUS]

function intersect(first: Rect, second: Rect): Rect {
  const x = Math.max(first.x, second.x)
  const y = Math.max(first.y, second.y)
  const width = Math.min(first.x + first.width, second.x + second.width) - x
  const height = Math.min(first.y + first.height, second.y + second.height) - y
  return { x, y, width: Math.max(width, 0), height: Math.max(height, 0) }
}

function grown(rect: Rect, by: number): Rect {
  return { x: rect.x - by, y: rect.y - by, width: rect.width + 2 * by, height: rect.height + 2 * by }
}

function sideOf(outline: Rect, bounds: Rect): Side {
  if (outline.x - TAB.width >= bounds.x) return 'left'
  if (outline.x + outline.width + TAB.width <= bounds.x + bounds.width) return 'right'
  return 'inside'
}

function clamp(value: number, low: number, high: number): number {
  return Math.min(Math.max(value, low), high)
}

// The tab beside `bar`, centred on it, within the height of `outline`.
function tabOf(outline: Rect, bar: Rect, side: Side): Rect {
  const height = Math.min(bar.height, TAB.height, outline.height)
  const y = clamp(bar.y + (bar.height - height) / 2, outline.y, outline.y + outline.height - height)
  const x = { left: outline.x - TAB.width, right: outline.x + outline.width, inside: outline.x }[side]
  return { x, y, width: TAB.width, height }
}

function radiiOf(loop: Point[]): number[] {
  return loop.map((point, index) => {
    const before = loop[(index + loop.length - 1) % loop.length]
    const after = loop[(index + 1) % loop.length]
    return convex(before, point, after) ? RADIUS : CONCAVE
  })
}

function rectPath(rect: Rect, corners: Corners): string {
  const [left, top, right, bottom] = [rect.x, rect.y, rect.x + rect.width, rect.y + rect.height]
  const points = [
    { x: left, y: top },
    { x: right, y: top },
    { x: right, y: bottom },
    { x: left, y: bottom },
  ]
  return roundedPath(points, corners)
}

function moved(rect: Rect, by: Point): Rect {
  return { ...rect, x: rect.x + by.x, y: rect.y + by.y }
}

// The paths of the outline and its tab, moved by `by`. Inside, the tab grows from the left edge.
function paths(outline: Rect, tab: Rect, side: Side, by: Point): Paths {
  const [box, foot] = [moved(outline, by), moved(tab, by)]
  const loops = union(side === 'inside' ? [box] : [box, foot])
  const joined = loops.map((loop) => roundedPath(loop, radiiOf(loop))).join(' ')
  const edge = rectPath(foot, side === 'left' ? [RADIUS, 0, 0, RADIUS] : [0, RADIUS, RADIUS, 0])
  return { outline: joined, edge, clip: side === 'inside' ? edge : `${joined} ${rectPath(box, ROUND)}` }
}

// The frame of `element` with its tab at `bar`, cut to `clip` (where the element shows) and the tab kept within
// `bounds` (the viewport); null where too little of the element shows.
export function frame(element: Rect, bar: Rect, clip: Rect, bounds: Rect): Frame | null {
  const outline = intersect(grown(element, OUTSET), intersect(clip, bounds))
  if (outline.width < 2 * RADIUS || outline.height < 2 * RADIUS) return null
  const side = sideOf(outline, bounds)
  const tab = tabOf(outline, bar, side)
  const glass = grown(tab, CONCAVE)
  const { outline: path, edge } = paths(outline, tab, side, ORIGIN)
  const cut = paths(outline, tab, side, { x: -glass.x, y: -glass.y }).clip
  return { side, box: outline, tab, outline: path, edge, glass, clip: cut }
}
