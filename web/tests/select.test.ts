import { expect, test } from 'vitest'
import type { ControlState } from '../src/protocol'
import { lassoed, ranged, swept, toggled, type Footprint } from '../src/select'
import { control } from './controls'

function bound(name: string, row: number, column: number, target = 'a:X'): ControlState {
  return control(name, { row, column, target })
}

// Two rows of three; k5 has no binding.
const CONTROLS = [
  bound('k1', 1, 1),
  bound('k2', 1, 2),
  bound('k3', 1, 3),
  bound('k4', 2, 1),
  bound('k5', 2, 2, ''),
  bound('k6', 2, 3),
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

// A row of 40 px cells, 10 px apart: c1 at 0..40, c2 at 50..90 (no binding), c3 at 100..140; 0..20 high.
function cell(control: string, left: number, bound = true): Footprint {
  return { control, bound, edges: { left, right: left + 40, top: 0, bottom: 20 } }
}

const CELLS = [cell('c1', 0), cell('c2', 50, false), cell('c3', 100)]
const NONE = { ctrl: false, shift: false }

test('a rectangle selects the bound cells it touches, edges included, in the order of the page', () => {
  expect(lassoed(['k1'], CELLS, { left: 130, top: 10, width: 200, height: 5 }, NONE)).toEqual(['c3'])
  expect(lassoed([], CELLS, { left: 40, top: 20, width: 60, height: 30 }, NONE)).toEqual(['c1', 'c3'])
  expect(lassoed([], CELLS, { left: 41, top: 0, width: 58, height: 20 }, NONE)).toEqual([])
  expect(lassoed(['c1'], CELLS, { left: 0, top: 21, width: 140, height: 10 }, NONE)).toEqual([])
})

test('a rectangle skips the cells without a binding', () => {
  expect(lassoed(['c2'], CELLS, { left: 60, top: 5, width: 10, height: 5 }, NONE)).toEqual([])
  expect(lassoed(['c2'], CELLS, { left: 60, top: 5, width: 10, height: 5 }, { ctrl: true, shift: false })).toEqual([
    'c2',
  ])
})

test('a rectangle with Ctrl adds the cells it touches, with Shift it takes them out', () => {
  const box = { left: 0, top: 0, width: 140, height: 20 }
  expect(lassoed(['k1', 'c3'], CELLS, box, { ctrl: true, shift: false })).toEqual(['k1', 'c3', 'c1'])
  expect(lassoed(['k1', 'c3'], CELLS, box, { ctrl: false, shift: true })).toEqual(['k1'])
})
