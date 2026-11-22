import { expect, test } from 'vitest'
import type { Corners } from '../src/geometry'
import { enclose, union } from '../src/plate'

const CELL = { width: 100, height: 50, corners: [10, 10, 10, 10] as Corners }

test('rects that touch are one loop, rects apart a loop each', () => {
  const touching = union([
    { x: 0, y: 0, width: 100, height: 50 },
    { x: 100, y: 0, width: 100, height: 50 },
  ])
  expect(touching).toEqual([
    [
      { x: 0, y: 0 },
      { x: 200, y: 0 },
      { x: 200, y: 50 },
      { x: 0, y: 50 },
    ],
  ])
  const apart = union([
    { x: 0, y: 0, width: 10, height: 10 },
    { x: 20, y: 0, width: 10, height: 10 },
  ])
  expect(apart).toHaveLength(2)
})

test('the tab grows out of the top of the first cell; its foot turns inward', () => {
  const found = enclose([{ x: 4, y: 40, ...CELL }], 60, 500)
  expect(found.tab).toEqual({ x: 0, y: 6, width: 60, height: 30 })
  expect(found.loops[0]).toEqual([
    { x: 0, y: 94 },
    { x: 0, y: 6 },
    { x: 60, y: 6 },
    { x: 60, y: 36 },
    { x: 108, y: 36 },
    { x: 108, y: 94 },
  ])
  expect(found.radii[0]).toEqual([14, 9, 9, 8, 14, 14])
})

test('a tab that would pass the limit ends at the right of the first plate', () => {
  expect(enclose([{ x: 400, y: 40, ...CELL }], 150, 500).tab.x).toBe(354)
})
