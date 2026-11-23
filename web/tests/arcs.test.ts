import { expect, test } from 'vitest'
import { arcPath, arcsOf, bandPath, knobRect, pickupArcs } from '../src/arcs'

test('an arc is a path along the ring, from the lower left clockwise', () => {
  expect(arcPath(0, 1)).toBe('M 4.636 17.364 A 9 9 0 1 1 17.364 17.364')
  expect(arcPath(0, 0.5)).toBe('M 4.636 17.364 A 9 9 0 0 1 11.000 2.000')
})

test('a bound float keeps a mark at its origin, also at 0', () => {
  const zero = arcsOf({ shape: 'continuous', from: 0, to: 0, origin: null })
  expect(zero.lit).toEqual([])
  expect(zero.mark?.path.startsWith('M 4.636 17.364')).toBe(true)
  const pan = arcsOf({ shape: 'continuous', from: 0.5, to: 0.25, origin: 0.5 })
  expect(pan.lit).toEqual([{ path: arcPath(0.25, 0.5), faded: false }])
  expect(pan.mark).not.toBeNull()
  expect(arcsOf({ shape: 'none' })).toEqual({ track: [{ path: arcPath(0, 1), faded: false }], mark: null, lit: [] })
})

test('a switch on an encoder is the full ring when on, the mark alone when off', () => {
  const whole = [{ path: arcPath(0, 1), faded: false }]
  expect(arcsOf({ shape: 'switch', on: true, hollow: false })).toEqual({ track: [], mark: null, lit: whole })
  const off = arcsOf({ shape: 'switch', on: false, hollow: true })
  expect([off.track, off.lit, off.mark === null]).toEqual([whole, [], false])
})

test('segments split the ring with gaps and light the lit ones', () => {
  const arcs = arcsOf({
    shape: 'segments',
    segments: [0, 1, 2].map((step) => ({ lit: step === 1, faded: step === 2 })),
  })
  expect([arcs.track.length, arcs.lit.length, arcs.mark]).toEqual([2, 1, null])
  expect(arcs.track[1].faded).toBe(true)
})

test('the travel left until pickup is an outline of a band around the ring', () => {
  const band = bandPath(0, 0.5)
  expect(band).toMatch(
    /^M [\d.]+ [\d.]+ A 11.75 11.75 0 0 1 11.000 -0.750 L 11.000 4.750 A 6.25 6.25 0 0 0 [\d.]+ [\d.]+ Z$/,
  )
  expect(bandPath(0, 1)).toContain('A 11.75 11.75 0 1 1')
})

test('the physical position is a tick across the ring; the band shows only while the control waits', () => {
  expect(pickupArcs({ at: 0.5, travel: null })).toEqual({ tick: 'M 11.000 5.500 L 11.000 -1.500', band: null })
  expect(pickupArcs({ at: 0.5, travel: [0, 0.5] }).band).toBe(bandPath(0, 0.5))
})

test('the virtual knob lies across the ring and turns to its position', () => {
  const knob = knobRect(0.5)
  expect(knob).toEqual({ x: 15.5, y: 8.75, width: 9, height: 4.5, rx: 1.5, transform: 'rotate(270.000 11 11)' })
  expect(knob.x + knob.width / 2).toBe(20)
  expect(knobRect(0).transform).toBe('rotate(135.000 11 11)')
  expect(knobRect(1).transform).toBe('rotate(405.000 11 11)')
})
