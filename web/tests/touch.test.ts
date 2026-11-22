import { afterEach, expect, test, vi } from 'vitest'
import { TAIL } from '../src/flare'
import { touch, touches } from '../src/state/touch'
import { touchedIn, touchLight } from '../src/touch'
import { control } from './controls'

const before = [
  control('k1', { physical: 0.2 }),
  control('s1', { kind: 'fader' }),
  control('b1', { kind: 'button', physical: 0 }),
  control('k2', { target: 'a:X', physical: 0.2 }),
]

afterEach(() => vi.useRealTimers())

test('a control without a binding is touched when its physical position changes; a button when pressed', () => {
  const moved = [{ ...before[0], physical: 0.3 }, { ...before[1], physical: 0.5 }, before[2], before[3]]
  expect(touchedIn(before, moved)).toEqual(['k1', 's1'])
  expect(touchedIn(before, [before[0], before[1], { ...before[2], physical: 1 }])).toEqual(['b1'])
  expect(touchedIn([{ ...before[2], physical: 1 }], [before[2]])).toEqual([])
})

test('a bound control, a binding that comes or goes, and the first snapshot are no touch', () => {
  expect(touchedIn(before, [{ ...before[3], physical: 0.4 }])).toEqual([])
  expect(touchedIn(before, [{ ...before[0], target: 'a:X', physical: 0.4 }])).toEqual([])
  expect(touchedIn([{ ...before[3], physical: 0.1 }], [{ ...before[3], target: '', physical: 0.4 }])).toEqual([])
  expect(touchedIn([], before)).toEqual([])
})

test('a touched control shows its position from the bottom; a button is lit', () => {
  expect(touchLight({ ...before[0], physical: 0.3 })).toEqual({ shape: 'continuous', from: 0, to: 0.3, origin: null })
  expect(touchLight(before[2])).toEqual({ shape: 'switch', on: true, hollow: false })
})

test('a control stays touched until the tail of the glow after its last touch', () => {
  vi.useFakeTimers()
  const moved = (physical: number) => [{ ...before[0], physical }]
  touch(before, moved(0.3))
  vi.advanceTimersByTime(TAIL - 100)
  touch(moved(0.3), moved(0.4))
  expect(touches.value.get('k1')).toBe(2)
  vi.advanceTimersByTime(TAIL - 100)
  expect(touches.value.has('k1')).toBe(true)
  vi.advanceTimersByTime(100)
  expect(touches.value.has('k1')).toBe(false)
})
