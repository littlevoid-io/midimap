import { expect, test } from 'vitest'
import { grid, scaled, trackSizes } from '../src/tracks'
import { control } from './controls'

test('a span spreads what its tracks lack over them', () => {
  const spans = [0, 1, 2, 3].map((start) => ({ start, length: 1, size: 40 }))
  expect(trackSizes([...spans, { start: 0, length: 4, size: 238 }], 4)).toEqual([53.5, 53.5, 53.5, 53.5])
  expect(trackSizes([{ start: 0, length: 2, size: 72 }, ...spans.slice(0, 2)], 2)).toEqual([40, 40])
})

test('a span raises the smallest of its tracks first: unequal tracks under it come out equal', () => {
  const spans = [40, 40, 24, 24, 16, 16].map((size, start) => ({ start, length: 1, size }))
  const faders = [0, 2].map((start) => ({ start, length: 4, size: 238 }))
  expect(trackSizes([...spans, ...faders], 6)).toEqual([53.5, 53.5, 53.5, 53.5, 53.5, 53.5])
  expect(trackSizes([...spans, { start: 0, length: 3, size: 112 }], 3)).toEqual([40, 40, 24])
  expect(trackSizes([...spans, { start: 0, length: 3, size: 136 }], 3)).toEqual([40, 40, 40])
})

test('tracks scale to the length with gaps between them, unrounded', () => {
  expect(scaled([1, 1, 2], 116)).toEqual({ sizes: [25, 25, 50], offsets: [0, 33, 66], gap: 8 })
  expect(scaled([1, 1], 99)).toEqual({ sizes: [45.5, 45.5], offsets: [0, 53.5], gap: 8 })
})

test('a run of joined controls is one body on the tracks: its natural widths spread over all of them', () => {
  const controls = [
    control('main', { row: 1, column: 1, join: 'main' }),
    control('press', { kind: 'button', row: 1, column: 2, join: 'main' }),
  ]
  expect(grid(controls, { width: 188, height: 56 }).columns.sizes).toEqual([90, 90])
})
