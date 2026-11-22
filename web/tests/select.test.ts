import { expect, test } from 'vitest'
import type { ControlState } from '../src/protocol'
import { ranged, swept, toggled } from '../src/select'

function control(name: string, row: number, column: number, target = 'a:X'): ControlState {
  const empty = {
    kind: 'encoder',
    label: '',
    text: '',
    position: null,
    color: null,
    group: '',
    auto: false,
    pinned: false,
  }
  return { control: name, row, column, target, ...empty }
}

// Two rows of three; k5 has no binding.
const CONTROLS = [
  control('k1', 1, 1),
  control('k2', 1, 2),
  control('k3', 1, 3),
  control('k4', 2, 1),
  control('k5', 2, 2, ''),
  control('k6', 2, 3),
]

test('a Shift click selects the bound controls of the rows and columns between two controls', () => {
  expect(ranged(CONTROLS, CONTROLS[1], CONTROLS[5])).toEqual(['k2', 'k3', 'k6'])
  expect(ranged(CONTROLS, CONTROLS[5], CONTROLS[0])).toEqual(['k1', 'k2', 'k3', 'k4', 'k6'])
  expect(ranged(CONTROLS, CONTROLS[3], CONTROLS[3])).toEqual(['k4'])
})

test('a Ctrl click adds a control to the selection or takes it out', () => {
  expect(toggled(['k1'], 'k2')).toEqual(['k1', 'k2'])
  expect(toggled(['k1', 'k2'], 'k1')).toEqual(['k2'])
})

test('a rectangle replaces the selection, adds to it with Ctrl and takes out of it with Shift', () => {
  expect(swept(['k1', 'k2'], ['k2', 'k3'], { ctrl: false, shift: false })).toEqual(['k2', 'k3'])
  expect(swept(['k1', 'k2'], ['k2', 'k3'], { ctrl: true, shift: false })).toEqual(['k1', 'k2', 'k3'])
  expect(swept(['k1', 'k2'], ['k2', 'k3'], { ctrl: false, shift: true })).toEqual(['k1'])
})
