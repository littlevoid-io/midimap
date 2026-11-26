// Where the overlay draws the outline and the tab of what a drag would carry.
import { expect, test } from 'vitest'
import { frame, TAB } from '../../src/adapters/frame.ts'

const VIEWPORT = { x: 0, y: 0, width: 1000, height: 800 }

function row(x: number, y = 100, width = 240, height = 28) {
  return { x, y, width, height }
}

test('the tab sits outside the left edge, centred on the bar, one shape with the outline', () => {
  const found = frame(row(300), row(300), VIEWPORT, VIEWPORT)
  expect(found?.side).toBe('left')
  expect(found?.tab).toEqual({ x: 298 - TAB.width, y: 100 + (28 - TAB.height) / 2, width: TAB.width, height: 24 })
  expect(found?.outline.match(/M/g)?.length).toBe(1)
  expect(found?.glass).toEqual({ x: 298 - TAB.width - 4, y: 98, width: TAB.width + 8, height: 32 })
})

test('at the left edge of the viewport the tab goes right of the row, else inside its left edge', () => {
  expect(frame(row(4), row(4), VIEWPORT, VIEWPORT)?.side).toBe('right')
  const wide = frame(row(4, 100, 990), row(4, 100, 990), VIEWPORT, VIEWPORT)
  expect([wide?.side, wide?.tab.x]).toEqual(['inside', 2])
})

test('a folder: the tab at its header, the outline around its body', () => {
  const found = frame(row(300, 100, 240, 300), row(300, 100, 240, 30), VIEWPORT, VIEWPORT)
  expect(found?.tab.y).toBe(103)
})

test('the outline is cut to where the element shows; nothing when too little of it does', () => {
  const clip = { x: 0, y: 0, width: 1000, height: 110 }
  const found = frame(row(300, 100, 240, 300), row(300, 100, 240, 30), clip, VIEWPORT)
  expect(found?.tab).toMatchObject({ y: 98, height: 12 })
  expect(frame(row(300, 120), row(300, 120), clip, VIEWPORT)).toBe(null)
})
