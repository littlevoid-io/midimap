import { expect, test } from 'vitest'
import type { Corners } from '../src/geometry'
import { controlTab, enclose, tabPath, union } from '../src/plate'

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

test('a control tab: buttons right of the group tab, the tab from under the group tab around them', () => {
  const found = controlTab({ x: 0, y: 6, width: 60, height: 30 }, 40, 500)
  expect(found.buttons).toEqual({ x: 62, y: 6, width: 40, height: 30 })
  expect(found.tab).toEqual({ x: 51, y: 6, width: 51, height: 30 })
  expect(found.corners).toEqual([0, 9])
})

test('a control tab near the limit has its buttons left of the group tab', () => {
  const found = controlTab({ x: 400, y: 6, width: 60, height: 30 }, 40, 470)
  expect(found.buttons.x).toBe(358)
  expect(found.tab).toEqual({ x: 358, y: 6, width: 51, height: 30 })
  expect(found.corners).toEqual([9, 0])
})

test('the outline of a control tab is open at the bottom and inset; its area is closed', () => {
  const found = { tab: { x: 0, y: 0, width: 20, height: 10 }, corners: [0, 0] as [number, number] }
  expect(tabPath(found, { inset: 1 })).not.toContain('Z')
  expect(tabPath(found, { inset: 1 })).toMatch(/^M1 10/)
  expect(tabPath(found, { by: { x: 5, y: 5 } })).toMatch(/^M5 15.*Z$/)
})

test('a tab that would pass the limit ends at the right of the first plate', () => {
  expect(enclose([{ x: 400, y: 40, ...CELL }], 150, 500).tab.x).toBe(354)
})
