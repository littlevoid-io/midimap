import { expect, test } from 'vitest'
import { loops, roundedPath } from '../src/outline'

test('cells in a line have one loop with four corners', () => {
  const cells = [
    { row: 3, column: 6 },
    { row: 3, column: 7 },
    { row: 3, column: 8 },
  ]
  expect(loops(cells)).toEqual([
    [
      { x: 5, y: 2 },
      { x: 8, y: 2 },
      { x: 8, y: 3 },
      { x: 5, y: 3 },
    ],
  ])
})

test('cells that share no edge have a loop each', () => {
  const found = loops([
    { row: 1, column: 1 },
    { row: 2, column: 2 },
    { row: 5, column: 1 },
  ])
  expect(found).toHaveLength(3)
  expect(found.every((loop) => loop.length === 4)).toBe(true)
})

test('an L of cells has six corners, and a ring has a loop inside', () => {
  const corner = [
    { row: 1, column: 1 },
    { row: 2, column: 1 },
    { row: 2, column: 2 },
  ]
  expect(loops(corner)[0]).toHaveLength(6)
  const ring = [1, 2, 3].flatMap((row) => [1, 2, 3].map((column) => ({ row, column })))
  const hollow = ring.filter((cell) => cell.row !== 2 || cell.column !== 2)
  expect(loops(hollow).map((loop) => loop.length)).toEqual([4, 4])
})

test('a path rounds every corner and closes', () => {
  const square = [
    { x: 0, y: 0 },
    { x: 100, y: 0 },
    { x: 100, y: 50 },
    { x: 0, y: 50 },
  ]
  expect(roundedPath(square, [10, 10, 30, 10])).toBe(
    'M0 10A10 10 0 0 1 10 0L90 0A10 10 0 0 1 100 10L100 25A25 25 0 0 1 75 50L10 50A10 10 0 0 1 0 40Z',
  )
})
