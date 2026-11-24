// The layer shown, the layers to show and their look, and the cells whose binding falls through from layer 1.
import { expect, test } from 'vitest'
import { fallsThrough, layersOf, lookOf, shownOf } from '../src/layers'
import { control } from './controls'

const looks = (snapshot: { layer: number; layers: number }) =>
  layersOf(snapshot).map((layer) => lookOf(layer, snapshot))

test('the layer shown is the one the host sets', () => {
  expect([shownOf(null), shownOf({ layer: 3, layers: 3 })]).toEqual([1, 3])
})

test('the layers to show reach the one shown past the last layer with rows', () => {
  expect(layersOf(null)).toEqual([1])
  expect(layersOf({ layer: 1, layers: 2 })).toEqual([1, 2])
  expect(layersOf({ layer: 3, layers: 2 })).toEqual([1, 2, 3])
  expect(layersOf({ layer: 4, layers: 1 })).toEqual([1, 2, 3, 4])
})

test('only the layer shown stands out; past the last layer with rows it is a draft', () => {
  expect(looks({ layer: 2, layers: 2 })).toEqual(['dimmed', 'shown'])
  expect(looks({ layer: 1, layers: 2 })).toEqual(['shown', 'dimmed'])
  expect(looks({ layer: 3, layers: 2 })).toEqual(['dimmed', 'dimmed', 'draft'])
  expect(lookOf(1, null)).toBe('shown')
})

test('a base or Shift binding falls through on another layer; an unbound cell and a layer binding do not', () => {
  const base = control('k1', { target: 'a:X' })
  expect([fallsThrough(base, 1), fallsThrough(base, 2)]).toEqual([false, true])
  expect(fallsThrough(control('k2'), 2)).toBe(false)
  expect(fallsThrough(control('k3', { target: 'a:Y', layer: 2 }), 2)).toBe(false)
  expect(fallsThrough(control('k4', { target: 'page.first', layer: 0 }), 2)).toBe(true)
})
