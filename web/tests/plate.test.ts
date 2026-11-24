import { expect, test } from 'vitest'
import type { Corners } from '../src/geometry'
import { controlTab, enclose, tabArea, tabPath, union } from '../src/plate'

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
  const found = controlTab(enclose([{ x: 4, y: 40, ...CELL }], 60, 500), 20, 500)
  expect(found.buttons).toEqual({ x: 62, y: 6, width: 20, height: 30 })
  expect(found.tab).toEqual({ x: 51, y: 6, width: 31, height: 30 })
  expect(found.corners).toEqual([0, 9, 0, 0])
})

test('a control tab near the limit has its buttons left of the group tab', () => {
  const found = controlTab(enclose([{ x: 404, y: 40, ...CELL }], 60, 520), 40, 500)
  expect(found.buttons.x).toBe(358)
  expect(found.tab).toEqual({ x: 358, y: 6, width: 51, height: 30 })
})

test('a control tab closes its outer bottom corner where no plate lies under it', () => {
  const plate = enclose([{ x: 4, y: 40, ...CELL }], 30, 500)
  expect(controlTab(plate, 40, 500).corners).toEqual([0, 9, 0, 0])
  expect(controlTab(plate, 90, 500).corners).toEqual([0, 9, 9, 0])
  expect(controlTab(enclose([{ x: 404, y: 40, ...CELL }], 60, 520), 40, 500).corners).toEqual([9, 0, 0, 9])
})

test('the path of a control tab: inset and moved', () => {
  const found = { tab: { x: 0, y: 0, width: 20, height: 10 }, corners: [0, 0, 0, 0] as Corners }
  expect(tabPath(found, { inset: 1 })).toMatch(/^M1 1.*Z$/)
  expect(tabPath(found, { by: { x: 5, y: 5 } })).toMatch(/^M5 5/)
})

test('an island that does not carry the tab is a plain plate, out of the tab area', () => {
  // The carrier in row 2; another island in row 1, two columns right: its plate lies beside the tab.
  const found = enclose(
    [
      { x: 4, y: 100, ...CELL },
      { x: 212, y: 40, ...CELL },
    ],
    60,
    500,
  )
  const index = found.loops.findIndex((loop) => loop.some((point) => point.x === 208))
  expect(found.loops[index]).toEqual([
    { x: 208, y: 36 },
    { x: 316, y: 36 },
    { x: 316, y: 94 },
    { x: 208, y: 94 },
  ])
  expect(found.radii[index]).toEqual([14, 14, 14, 14])
  const area = tabArea(found)
  expect(area).toEqual({ x: 0, y: 66, width: 68, height: 30 })
  expect(area.x + area.width).toBeLessThan(208)
})

test('a tab that would pass the limit ends at the right of the first plate', () => {
  expect(enclose([{ x: 400, y: 40, ...CELL }], 150, 500).tab.x).toBe(354)
})
