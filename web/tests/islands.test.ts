import { expect, test } from 'vitest'
import type { Corners } from '../src/geometry'
import { carrier, islands } from '../src/islands'

const CORNERS = [10, 10, 10, 10] as Corners
// Cells of 100 x 50, 8 apart: their plates touch.
function cell(column: number, row: number) {
  return { x: column * 108, y: row * 58, width: 100, height: 50, corners: CORNERS }
}

test('cells whose plates share an edge are one island; a corner or a gap parts them', () => {
  expect(islands([cell(0, 0), cell(1, 0), cell(1, 1)])).toEqual([[0, 1, 2]])
  expect(islands([cell(0, 0), cell(1, 1)])).toEqual([[0], [1]])
  expect(islands([cell(0, 0), cell(2, 0)])).toEqual([[0], [1]])
})

// A group in three islands: top right, left of row 2, a cell below.
const SPLIT = [cell(7, 0), cell(0, 1), cell(2, 7)]

test('the tab goes on the island of the selected cell', () => {
  expect(carrier(SPLIT, [1])).toBe(1)
  expect(carrier(SPLIT, [2])).toBe(2)
})

test('of several islands, the one whose top left cell is highest, then leftmost', () => {
  expect(carrier(SPLIT, [1, 2])).toBe(1)
  expect(carrier(SPLIT, [0, 1, 2])).toBe(0)
  expect(carrier([cell(3, 1), cell(0, 1)], [0, 1])).toBe(1)
})

test('on its island, the top left cell carries the tab', () => {
  expect(carrier([cell(1, 1), cell(1, 0), cell(0, 0), cell(4, 0)], [0])).toBe(2)
})
