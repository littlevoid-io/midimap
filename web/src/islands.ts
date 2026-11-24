// The islands of a plate: the sets of its cells whose plates (`outset`) share an edge, as `union` joins them into one
// loop. Cells that touch only at a corner are islands apart, as their loops are.
import type { Cornered, Rect } from './geometry'
import { outset } from './plate'

const NEAR = 0.5

// True where two rects share a stretch of edge or overlap.
function touching(first: Rect, second: Rect): boolean {
  const across = Math.min(first.x + first.width, second.x + second.width) - Math.max(first.x, second.x)
  const down = Math.min(first.y + first.height, second.y + second.height) - Math.max(first.y, second.y)
  return across > -NEAR && down > -NEAR && Math.max(across, down) > NEAR
}

// The islands of `cells`, each as the indexes of its cells.
export function islands(cells: Cornered[]): number[][] {
  const plates = cells.map(outset)
  const left = new Set(plates.keys())
  const found: number[][] = []
  for (const start of plates.keys()) {
    if (!left.delete(start)) continue
    const island = [start]
    for (let i = 0; i < island.length; i++) {
      const joined = [...left].filter((other) => touching(plates[island[i]], plates[other]))
      for (const other of joined) left.delete(other)
      island.push(...joined)
    }
    found.push(island)
  }
  return found
}

// Of `indexes`, the cell that comes first: the highest top, then the leftmost.
function topLeft(cells: Rect[], indexes: number[]): number {
  return indexes.reduce((best, index) => {
    const [cell, other] = [cells[index], cells[best]]
    const higher = cell.y < other.y - NEAR
    return higher || (Math.abs(cell.y - other.y) < NEAR && cell.x < other.x) ? index : best
  })
}

// The cell that carries the tab: the top left cell of the island that holds one of the `chosen` cells; of several,
// the island whose top left cell comes first. `chosen` holds at least one index.
export function carrier(cells: Cornered[], chosen: number[]): number {
  const held = islands(cells).filter((island) => island.some((index) => chosen.includes(index)))
  return topLeft(
    cells,
    held.map((island) => topLeft(cells, island)),
  )
}
