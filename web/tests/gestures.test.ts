import { expect, test } from 'vitest'
import {
  clamp,
  dragged,
  isDouble,
  isNear,
  notched,
  pointOf,
  rollBase,
  scaleOf,
  wheelStep,
  type Drag,
} from '../src/gestures'

const START: Drag = { pointer: 1, position: 0.5, point: { x: 100, y: 300 }, travel: 200, horizontal: false }
const TURN: Drag = { ...START, horizontal: true }

test('a drag up moves the position up by its share of the travel, down moves it down', () => {
  expect(dragged(START, { x: 100, y: 250 }, 1)).toEqual({ ...START, position: 0.75, point: { x: 100, y: 250 } })
  expect(dragged(START, { x: 100, y: 340 }, 1).position).toBeCloseTo(0.3)
})

test('a drag starts from the position at the press: no jump without a move', () => {
  expect(dragged(START, { x: 100, y: 300 }, 1)).toEqual(START)
})

test('a vertical drag ignores sideways moves; a horizontal one also counts right as up', () => {
  expect(dragged(START, { x: 160, y: 300 }, 1).position).toBe(0.5)
  expect(dragged(TURN, { x: 150, y: 300 }, 1).position).toBeCloseTo(0.75)
  expect(dragged(TURN, { x: 80, y: 300 }, 1).position).toBeCloseTo(0.4)
  expect(dragged(TURN, { x: 150, y: 350 }, 1).position).toBeCloseTo(0.5)
})

test('a drag goes on beyond the page: a point outside it still counts', () => {
  expect(dragged(START, { x: 100, y: -60 }, 0.1).position).toBeCloseTo(0.68)
})

test('a drag stays in 0..1 and turns back at once from an end', () => {
  const top = dragged(START, { x: 100, y: 0 }, 1)
  expect(top.position).toBe(1)
  expect(dragged(top, { x: 100, y: 20 }, 1).position).toBeCloseTo(0.9)
  expect(dragged(START, { x: 100, y: 900 }, 1).position).toBe(0)
})

test('fine adjustment shortens the step; a change of scale during a drag does not jump', () => {
  const fine = dragged(START, { x: 100, y: 200 }, 0.1)
  expect(fine.position).toBeCloseTo(0.55)
  expect(dragged(fine, { x: 100, y: 180 }, 1).position).toBeCloseTo(0.65)
})

test('Shift scales a mouse or pen drag; touch has no fine mode', () => {
  expect(scaleOf(true, 'mouse', 0.1)).toBe(0.1)
  expect(scaleOf(true, 'pen', 0.1)).toBe(0.1)
  expect(scaleOf(true, 'touch', 0.1)).toBe(1)
  expect(scaleOf(false, 'mouse', 0.1)).toBe(1)
})

test('a wheel notch steps one step of a value with steps, else the step, finer with Shift', () => {
  expect(wheelStep(5, 0.01, 1)).toBe(0.25)
  expect(wheelStep(5, 0.01, 0.1)).toBe(0.25)
  expect(wheelStep(0, 0.01, 1)).toBe(0.01)
  expect(wheelStep(0, 0.01, 0.1)).toBeCloseTo(0.001)
})

test('the wheel turned up adds a step, down takes one; the size of a delta does not count', () => {
  expect(notched(0.5, -100, 0.25)).toBe(0.75)
  expect(notched(0.5, 3, 0.25)).toBe(0.25)
  expect(notched(0.9, -100, 0.25)).toBe(1)
  expect(notched(0.5, 0, 0.25)).toBe(0.5)
})

test('a notch counts from the notch before while the host has not answered, then from the host', () => {
  const roll = { position: 0.8, time: 1000 }
  expect(rollBase(roll, 0.5, 1100, 250)).toBe(0.8)
  expect(rollBase(roll, 0.5, 1300, 250)).toBe(0.5)
  expect(rollBase(null, 0.5, 1100, 250)).toBe(0.5)
})

test('a second press within the limit is a double click', () => {
  expect(isDouble(1000, 1300, 400)).toBe(true)
  expect(isDouble(1000, 1500, 400)).toBe(false)
  expect(isDouble(-Infinity, 0, 400)).toBe(false)
})

test('a point of the host maps onto the panel from its bottom left, also beyond it', () => {
  const page = { left: 0, top: 0, width: 800, height: 400 }
  expect(pointOf(0.25, 0.75, page)).toEqual({ x: 200, y: 100 })
  expect(pointOf(-0.5, 1.5, page)).toEqual({ x: -400, y: -200 })
  expect(pointOf(0.25, 0.75, { ...page, left: 50, top: 30 })).toEqual({ x: 250, y: 130 })
})

test('a point within the padding of a shape is near it, edges included; one beyond is not', () => {
  const box = { left: 10, top: 20, right: 30, bottom: 25 }
  expect(isNear(box, { x: 20, y: 22 }, 4)).toBe(true)
  expect(isNear(box, { x: 6, y: 29 }, 4)).toBe(true)
  expect(isNear(box, { x: 5, y: 22 }, 4)).toBe(false)
  expect(isNear(box, { x: 20, y: 30 }, 4)).toBe(false)
  expect(isNear(box, { x: 31, y: 22 }, 0)).toBe(false)
})

test('clamp keeps a position in 0..1', () => {
  expect([clamp(-0.2), clamp(0.4), clamp(1.3)]).toEqual([0, 0.4, 1])
})
