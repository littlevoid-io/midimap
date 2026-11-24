// The layer shown, and the cells whose binding falls through from the base layer.
import { expect, test } from 'vitest'
import { fallsThrough, shownOf } from '../src/layers'
import { control } from './controls'

test('the layer held at the device is shown over the one picked', () => {
  expect([shownOf(null), shownOf({ layer: 'solo', held: '' }), shownOf({ layer: 'solo', held: 'shift' })]).toEqual([
    '',
    'solo',
    'shift',
  ])
})

test('a base binding falls through on another layer; an unbound cell and a layer binding do not', () => {
  const base = control('k1', { target: 'a:X' })
  expect([fallsThrough(base, ''), fallsThrough(base, 'shift')]).toEqual([false, true])
  expect(fallsThrough(control('k2'), 'shift')).toBe(false)
  expect(fallsThrough(control('k3', { target: 'a:Y', layer: 'shift' }), 'shift')).toBe(false)
})
