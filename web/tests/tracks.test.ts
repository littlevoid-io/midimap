import { expect, test } from 'vitest'
import { scaled, trackSizes } from '../src/tracks'

test('a span spreads what its tracks lack over them', () => {
  const spans = [0, 1, 2, 3].map((start) => ({ start, length: 1, size: 40 }))
  expect(trackSizes([...spans, { start: 0, length: 4, size: 238 }], 4)).toEqual([53.5, 53.5, 53.5, 53.5])
  expect(trackSizes([{ start: 0, length: 2, size: 72 }, ...spans.slice(0, 2)], 2)).toEqual([40, 40])
})

test('tracks scale to whole pixels with gaps between them', () => {
  expect(scaled([1, 1, 2], 116)).toEqual({ sizes: [25, 25, 50], offsets: [0, 33, 66] })
})
