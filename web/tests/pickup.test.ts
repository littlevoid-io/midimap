import { expect, test } from 'vitest'
import { knobOf, pickupOf, spanStyle } from '../src/pickup'
import { control } from './controls'

const fader = control('s1', { kind: 'fader', target: 'a:L', type: 'float', position: 0.6, physical: 0.2 })

test('a bound encoder or fader shows its physical position, and the travel left while it waits for pickup', () => {
  expect(pickupOf(fader, true)).toEqual({ at: 0.2, travel: null })
  expect(pickupOf({ ...fader, pickup: true }, true)).toEqual({ at: 0.2, travel: [0.2, 0.6] })
  expect(pickupOf({ ...fader, pickup: true, physical: 0.9 }, true)).toEqual({ at: 0.9, travel: [0.6, 0.9] })
  expect(pickupOf({ ...fader, kind: 'encoder', pickup: true }, true)).toEqual({ at: 0.2, travel: [0.2, 0.6] })
})

test('no indicator while hidden, unbound, on a button, or before the control sent its position', () => {
  expect(pickupOf(fader, false)).toBeNull()
  expect(pickupOf({ ...fader, target: '' }, true)).toBeNull()
  expect(pickupOf({ ...fader, kind: 'button' }, true)).toBeNull()
  expect(pickupOf({ ...fader, kind: 'encoder' }, true)).toBeNull()
  expect(pickupOf({ ...fader, physical: null }, true)).toBeNull()
  expect(pickupOf({ ...fader, position: null }, true)).toBeNull()
})

test('the virtual knob of a bound encoder or fader sits at the position of its parameter, not the physical one', () => {
  expect(knobOf({ ...fader, pickup: true })).toBe(0.6)
  expect(knobOf({ ...fader, kind: 'encoder', physical: null })).toBe(0.6)
  expect(knobOf({ ...fader, target: '' })).toBeNull()
  expect(knobOf({ ...fader, kind: 'button' })).toBeNull()
  expect(knobOf({ ...fader, position: null })).toBeNull()
})

test('a span of a track runs either way from its lower end', () => {
  expect(spanStyle(0.5, 0.25)).toEqual({ bottom: '25%', height: '25%' })
  expect(spanStyle(0, 1)).toEqual({ bottom: '0%', height: '100%' })
})
