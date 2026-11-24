// The layer shown, the layers to show, and the cells whose binding falls through from layer 1.
import { expect, test } from 'vitest'
import { fallsThrough, layersOf, shownOf } from '../src/layers'
import { control } from './controls'

test('the layer held at the device is shown over the one picked', () => {
  const picked = { layer: 3, held: 0, layers: 3 }
  expect([shownOf(null), shownOf(picked), shownOf({ ...picked, held: 2 })]).toEqual([1, 3, 2])
})

test('the layers to show reach the one shown past the last layer with rows', () => {
  expect(layersOf(null)).toEqual([1])
  expect(layersOf({ layer: 1, held: 0, layers: 2 })).toEqual([1, 2])
  expect(layersOf({ layer: 3, held: 0, layers: 2 })).toEqual([1, 2, 3])
  expect(layersOf({ layer: 1, held: 4, layers: 1 })).toEqual([1, 2, 3, 4])
})

test('a base binding falls through on another layer; an unbound cell and a layer binding do not', () => {
  const base = control('k1', { target: 'a:X' })
  expect([fallsThrough(base, 1), fallsThrough(base, 2)]).toEqual([false, true])
  expect(fallsThrough(control('k2'), 2)).toBe(false)
  expect(fallsThrough(control('k3', { target: 'a:Y', layer: 2 }), 2)).toBe(false)
})
