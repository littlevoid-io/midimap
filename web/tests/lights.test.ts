import { expect, test } from 'vitest'
import { iconLightOf, lightOf, pulses, windowed } from '../src/lights'
import type { ControlState } from '../src/protocol'
import { control } from './controls'

test('a window of segments moves only when fewer than two items show beyond the item, and says what it leaves out', () => {
  expect(windowed(4, 3, 5)).toEqual({ start: 0, size: 4, before: false, after: false })
  expect(windowed(12, 0, 8)).toEqual({ start: 0, size: 8, before: false, after: true })
  expect(windowed(12, 5, 8).start).toBe(0)
  expect(windowed(12, 6, 8).start).toBe(1)
  expect(windowed(12, 3, 8, 1).start).toBe(1)
  expect(windowed(12, 2, 8, 1).start).toBe(0)
  expect(windowed(12, 11, 8, 1)).toEqual({ start: 4, size: 8, before: true, after: false })
  expect(windowed(12, 0, 8, 4).start).toBe(0)
})

test('after a move of the window the unlit segments ahead of the lit one pulse in turn, the furthest first', () => {
  const segments = [false, false, true, false, false].map((lit) => ({ lit, faded: 0 as const }))
  expect(pulses(segments, { direction: 1, count: 1 })).toEqual([null, null, null, 1, 0])
  expect(pulses(segments, { direction: -1, count: 2 })).toEqual([0, 1, null, null, null])
  expect(pulses(segments, undefined)).toEqual([null, null, null, null, null])
})

test('a menu lights its item; beyond the limit of the kind its window fades at the cut ends', () => {
  const small = lightOf(control('b1', { kind: 'button', target: 'a:M', type: 'menu', steps: 4, index: 1 }))
  expect(small).toEqual({
    shape: 'segments',
    segments: [0, 1, 2, 3].map((step) => ({ lit: step === 1, faded: 0 })),
  })
  const large = lightOf(control('b1', { kind: 'button', target: 'a:M', type: 'menu', steps: 9, index: 4 }), 2)
  expect(large.shape === 'segments' && large.segments.map((segment) => [segment.lit, segment.faded])).toEqual([
    [false, 2],
    [false, 1],
    [true, 0],
    [false, 1],
    [false, 2],
  ])
})

test('an int fills its segments up to the value, and beyond the limit of the kind is drawn as a float', () => {
  const int = lightOf(control('k1', { target: 'a:N', type: 'int', steps: 4, index: 2, position: 0.66 }))
  expect(int.shape === 'segments' && int.segments.map((segment) => segment.lit)).toEqual([true, true, true, false])
  const wide = lightOf(control('k1', { target: 'a:N', type: 'int', steps: 13, index: 2, position: 0.2 }))
  expect(wide).toEqual({ shape: 'continuous', from: 0, to: 0.2, origin: null })
})

test('an int at its minimum lights its first segment', () => {
  const lowest = lightOf(control('k1', { target: 'a:N', type: 'int', steps: 5, index: 0, position: 0 }))
  expect(lowest.shape === 'segments' && lowest.segments.map((segment) => segment.lit)).toEqual([
    true,
    false,
    false,
    false,
    false,
  ])
})

test('a toggle on an encoder or a fader is a switch, on by its value, not by the position of the control', () => {
  for (const kind of ['encoder', 'fader']) {
    const toggle = control('k1', { kind, target: 'a:T', type: 'toggle', position: 0.8, index: 0 })
    expect(lightOf(toggle)).toEqual({ shape: 'switch', on: false, hollow: false })
    expect(lightOf({ ...toggle, position: 0.2, index: 1 })).toEqual({ shape: 'switch', on: true, hollow: false })
  }
})

test('a pulse on an encoder above its middle is off; it is on while it flashes', () => {
  const pulse = control('k1', { target: 'a:F', type: 'pulse', position: 0.8, index: 0 })
  expect(lightOf(pulse)).toEqual({ shape: 'switch', on: false, hollow: true })
  expect(lightOf({ ...pulse, index: 1 })).toEqual({ shape: 'switch', on: true, hollow: true })
})

test('a float runs from its origin; switches are solid or hollow', () => {
  const pan = lightOf(control('s1', { kind: 'fader', target: 'a:P', type: 'float', position: 0.3, origin: 0.5 }))
  expect(pan).toEqual({ shape: 'continuous', from: 0.5, to: 0.3, origin: 0.5 })
  const toggle = control('b1', { kind: 'button', target: 'a:T', type: 'toggle', position: 1, index: 1 })
  expect(lightOf(toggle)).toEqual({ shape: 'switch', on: true, hollow: false })
  for (const type of ['pulse', 'momentary', 'action'])
    expect(lightOf({ ...toggle, type, position: 0, index: 0 })).toEqual({ shape: 'switch', on: false, hollow: true })
  expect(lightOf(control('b1'))).toEqual({ shape: 'none' })
})

test('an icon is the light: neutral unbound, hollow at rest when held, else lit by its level', () => {
  const iconOf = (button: ControlState) => iconLightOf(lightOf(button), button.position)
  const button = { kind: 'button', icon: 'chevron-left' }
  expect(iconOf(control('b1', button))).toEqual({ state: 'none', level: 0 })
  const action = control('b1', { ...button, target: 'page.next', type: 'action', position: 0 })
  expect(iconOf(action)).toEqual({ state: 'hollow', level: 0 })
  expect(iconOf({ ...action, position: 1 })).toEqual({ state: 'level', level: 1 })
  const toggle = control('b1', { ...button, target: 'a:T', type: 'toggle', position: 0 })
  expect(iconOf(toggle)).toEqual({ state: 'level', level: 0 })
  const float = control('b1', { ...button, target: 'a:F', type: 'float', position: 0.4 })
  expect(iconOf(float)).toEqual({ state: 'level', level: 0.4 })
})
