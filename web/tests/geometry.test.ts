import { expect, test } from 'vitest'
import { insertBar, joints, place, span, type Placed } from '../src/geometry'
import { grid } from '../src/tracks'
import { control } from './controls'

// A split button: two halves of one join in a row, and an encoder beside it.
const SPLIT = [
  control('up', { kind: 'button', row: 1, column: 1, join: 'page' }),
  control('down', { kind: 'button', row: 1, column: 2, join: 'page' }),
  control('k1', { row: 1, column: 3 }),
]

test('controls of one join touch on their shared sides', () => {
  expect(joints(SPLIT[0], SPLIT)).toEqual([false, true, false, false])
  expect(joints(SPLIT[1], SPLIT)).toEqual([false, false, false, true])
  expect(joints(SPLIT[2], SPLIT)).toEqual([false, false, false, false])
  const stack = [control('a', { row: 1, join: 'x', width: 2 }), control('b', { row: 2, column: 2, join: 'x' })]
  expect(joints(stack[0], stack)).toEqual([false, false, true, false])
})

test('a joined control reaches to the seam and rounds only its outer corners', () => {
  const layout = grid(SPLIT, { width: 268, height: 56 })
  expect(layout.columns).toEqual({ sizes: [72, 72, 108], offsets: [0, 80, 160], gap: 8 })
  expect(place(SPLIT[0], SPLIT, layout)).toEqual({
    x: 0,
    y: 0,
    width: 75,
    height: 56,
    corners: [10, 3, 3, 10],
    gap: 8,
  })
  expect(place(SPLIT[1], SPLIT, layout)).toEqual({
    x: 77,
    y: 0,
    width: 75,
    height: 56,
    corners: [3, 10, 10, 3],
    gap: 2,
  })
  expect(place(SPLIT[2], SPLIT, layout).corners).toEqual([10, 10, 10, 10])
})

// Tracks of 108, 72, 50 and 50 px under a run of three pads, the middle one over two tracks.
const PADS = [
  control('k1', { row: 1, column: 1 }),
  control('b1', { kind: 'button', row: 1, column: 2 }),
  control('k2', { row: 1, column: 3, width: 2 }),
  control('a', { kind: 'button', row: 2, column: 1, join: 'pads' }),
  control('b', { kind: 'button', row: 2, column: 2, width: 2, join: 'pads' }),
  control('c', { kind: 'button', row: 2, column: 4, join: 'pads' }),
]

test('the controls of a run are equally wide over its tracks, SEAM apart, whatever their width', () => {
  const layout = grid(PADS, { width: 304, height: 104 })
  expect(layout.columns.sizes).toEqual([108, 72, 50, 50])
  const pads = PADS.slice(3).map((pad) => place(pad, PADS, layout))
  expect(pads.map(({ x, width }) => [x, width])).toEqual([
    [0, 100],
    [102, 100],
    [204, 100],
  ])
  expect(pads.map((pad) => pad.corners)).toEqual([
    [10, 3, 3, 10],
    [3, 3, 3, 3],
    [3, 10, 10, 3],
  ])
  expect(PADS.slice(3).map((pad) => span(pad, PADS, layout).x)).toEqual([0, 104, 208])
})

test('a placed control has its edges on whole pixels', () => {
  const layout = grid(PADS, { width: 305, height: 105 })
  const pads = PADS.slice(3).map((pad) => place(pad, PADS, layout))
  expect(pads.map(({ x, width }) => [x, width])).toEqual([
    [0, 100],
    [102, 101],
    [205, 100],
  ])
  expect(
    PADS.map((one) => place(one, PADS, layout)).every((placed) => Number.isInteger(placed.y + placed.height)),
  ).toBe(true)
})

test('a control with a size sits at the end of its tracks and the control joined before it reaches to it', () => {
  const row = [
    control('solo', { kind: 'button', row: 1, column: 1, join: 'bar' }),
    control('novation', { kind: 'button', row: 1, column: 2, join: 'bar', size: 40 }),
    control('b1', { kind: 'button', row: 1, column: 3, join: 'bar' }),
  ]
  const layout = grid(row, { width: 232, height: 40 })
  const [solo, novation, b1] = row.map((one) => place(one, row, layout))
  expect([novation.x, novation.width]).toEqual([b1.x - 2 - 40, 40])
  expect([solo.x, solo.width, solo.x + solo.width]).toEqual([0, novation.x - 2, novation.x - 2])
})

test('a space joins nothing: the control before it reaches to it with round corners, the one after keeps its gap', () => {
  const solo = control('solo', { kind: 'button', row: 1, column: 1, join: 'bar' })
  const novation = control('novation', { kind: 'button', row: 1, column: 2, join: 'bar', size: 40 })
  const row = [
    control('mute', { kind: 'button', row: 2, column: 1, join: 'row' }),
    control('gap', { kind: 'space', row: 2, column: 2, join: 'row', size: 40 }),
    control('b9', { kind: 'button', row: 2, column: 3, join: 'row' }),
  ]
  const all = [solo, novation, control('b1', { kind: 'button', row: 1, column: 3, join: 'bar' }), ...row]
  const layout = grid(all, { width: 232, height: 88 })
  const [mute, , b9] = row.map((one) => place(one, all, layout))
  expect([mute.x, mute.width, mute.corners]).toEqual([0, place(solo, all, layout).width, [10, 10, 10, 10]])
  expect([b9.x, b9.gap, b9.corners]).toEqual([layout.columns.offsets[2], 8, [10, 10, 10, 10]])
})

test('the insert bar sits in the middle of the gap before a control', () => {
  const placed: Placed = { x: 0, y: 0, width: 10, height: 10, corners: [10, 10, 10, 10], gap: 8 }
  expect(insertBar(placed)).toEqual({ left: '-5.5px', width: '3px' })
  expect(insertBar({ ...placed, gap: 2 })).toEqual({ left: '-2px', width: '2px' })
})
