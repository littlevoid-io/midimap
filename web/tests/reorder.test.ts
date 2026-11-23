import { expect, test } from 'vitest'
import { barOf, landing } from '../src/reorder'

// The centers of four thumbs, 20 px apart.
const CENTERS = [10, 30, 50, 70]

test('a thumb lands after each other thumb whose center is left of the pointer', () => {
  expect([5, 25, 35, 55, 90].map((x) => landing(x, CENTERS, 1))).toEqual([1, 1, 2, 3, 4])
  expect([5, 25, 35, 55, 90].map((x) => landing(x, CENTERS, 4))).toEqual([1, 2, 3, 4, 4])
})

test('a thumb released near its own center stays where it is', () => {
  expect(landing(32, CENTERS, 2)).toBe(2)
  expect(landing(28, CENTERS, 2)).toBe(2)
})

test('the bar shows on the side of the thumb the dragged one comes to', () => {
  expect([1, 2, 3, 4].map((thumb) => barOf(thumb, 3, 1))).toEqual(['before', '', '', ''])
  expect([1, 2, 3, 4].map((thumb) => barOf(thumb, 1, 3))).toEqual(['', '', 'after', ''])
})

test('no bar while the thumb would stay or is not dragged', () => {
  expect([1, 2, 3].map((thumb) => barOf(thumb, 2, 2))).toEqual(['', '', ''])
  expect([1, 2, 3].map((thumb) => barOf(thumb, 2, 0))).toEqual(['', '', ''])
})
