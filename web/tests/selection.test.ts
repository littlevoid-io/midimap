import { expect, test } from 'vitest'
import type { ControlState } from '../src/protocol'
import { classify, handleOf, holds, parametersOf, restoring, SELECTION } from '../src/selection'
import { control } from './controls'

function bound(name: string, group = '', auto = false): ControlState {
  return control(name, { target: `a:${name}`, group, auto })
}

// Group `g` on k1 to k3, a loose binding on k4, k5 and k10 without one, the auto group `/a` on k6 and k7, group `h`
// on k8 and k9.
const CONTROLS = [
  bound('k1', 'g'),
  bound('k2', 'g'),
  bound('k3', 'g'),
  bound('k4'),
  control('k5'),
  bound('k6', '/a', true),
  bound('k7', '/a', true),
  bound('k8', 'h'),
  bound('k9', 'h'),
  control('k10'),
]
const G = { kind: 'group', name: 'g' }
const AUTO = { kind: 'auto', name: '/a' }

function pick(...indices: number[]): ControlState[] {
  return indices.map((index) => CONTROLS[index])
}

test('nothing selected', () => {
  const none = { kind: 'none', picked: [], bound: [], control: null, group: null, members: [] }
  expect(classify([], CONTROLS)).toEqual(none)
})

test('(a) one control of a group is a control with its group', () => {
  const found = { kind: 'control', control: CONTROLS[1], group: G, members: pick(0, 1, 2) }
  expect(classify(pick(1), CONTROLS)).toMatchObject(found)
  expect(classify(pick(5), CONTROLS)).toMatchObject({ kind: 'control', group: AUTO, members: pick(5, 6) })
  expect(classify(pick(3), CONTROLS)).toMatchObject({ kind: 'control', control: CONTROLS[3], group: null })
})

test('one control of a group of one stays a control, also beside controls without a binding', () => {
  const alone = [bound('k1', 'g'), control('k2')]
  expect(classify(alone.slice(0, 1), alone).kind).toBe('control')
  expect(classify(alone, alone)).toMatchObject({ kind: 'control', control: alone[0] })
})

test('one binding beside controls without one is a control', () => {
  expect(classify(pick(1, 4), CONTROLS)).toMatchObject({ kind: 'control', control: CONTROLS[1], group: G })
  expect(classify(pick(3, 4, 9), CONTROLS)).toMatchObject({ kind: 'control', control: CONTROLS[3], group: null })
})

test('(b) part of a group is several controls in that group', () => {
  expect(classify(pick(0, 1), CONTROLS)).toMatchObject({ kind: 'controls', group: G, members: pick(0, 1, 2) })
  expect(classify(pick(0, 1, 4), CONTROLS)).toMatchObject({ kind: 'controls', group: G })
})

test('(c) every control of a group is the group', () => {
  expect(classify(pick(0, 1, 2), CONTROLS)).toMatchObject({ kind: 'group', control: null, group: G })
  expect(classify(pick(5, 6), CONTROLS)).toMatchObject({ kind: 'group', group: AUTO })
})

test('(d) a control without a binding beside a whole group leaves it the group', () => {
  expect(classify(pick(0, 1, 2, 4), CONTROLS)).toMatchObject({ kind: 'group', bound: pick(0, 1, 2), group: G })
  expect(classify(pick(4, 5, 6, 9), CONTROLS)).toMatchObject({ kind: 'group', group: AUTO })
})

test('(e) a loose binding beside a whole group makes several controls without a group', () => {
  expect(classify(pick(0, 1, 2, 3), CONTROLS)).toMatchObject({ kind: 'controls', group: null, members: [] })
  expect(classify(pick(3, 5, 6), CONTROLS)).toMatchObject({ kind: 'controls', group: null })
})

test('(f) a binding of another group beside a whole group makes several controls without a group', () => {
  expect(classify(pick(0, 1, 2, 7), CONTROLS)).toMatchObject({ kind: 'controls', group: null, members: [] })
  expect(classify(pick(0, 1, 2, 5), CONTROLS)).toMatchObject({ kind: 'controls', group: null })
  expect(classify(pick(5, 6, 7, 8), CONTROLS)).toMatchObject({ kind: 'controls', group: null })
})

test('(g) parts of two groups are several controls without a group', () => {
  expect(classify(pick(0, 1, 7), CONTROLS)).toMatchObject({ kind: 'controls', group: null, members: [] })
  expect(classify(pick(1, 4, 5), CONTROLS)).toMatchObject({ kind: 'controls', group: null })
})

test('(h) controls without a binding are several controls, one of them a control', () => {
  const several = { kind: 'controls', bound: [], control: null, group: null, members: [] }
  expect(classify(pick(4, 9), CONTROLS)).toMatchObject(several)
  expect(classify(pick(4), CONTROLS)).toMatchObject({ kind: 'control', bound: [], control: CONTROLS[4], group: null })
})

test('a group of the map and the auto group with the same name are two groups', () => {
  const twins = [bound('k1', 'g'), bound('k2', 'g', true)]
  expect(classify(twins, twins)).toMatchObject({ kind: 'controls', group: null })
})

test('the parameters of a whole group, of several controls and of one control', () => {
  expect(parametersOf(classify(pick(0, 1, 2), CONTROLS))).toEqual({ kind: 'group', name: 'g' })
  expect(parametersOf(classify(pick(5, 6), CONTROLS))).toEqual({ kind: 'auto', name: '/a' })
  expect(parametersOf(classify(pick(0, 3), CONTROLS))).toEqual(SELECTION)
  expect(parametersOf(classify(pick(1), CONTROLS))).toEqual({ kind: 'control', name: 'k2' })
})

test('no parameters without a binding that drives one', () => {
  const page = control('pageup', { target: 'page.previous', type: 'action' })
  expect(parametersOf(classify([], CONTROLS))).toBeNull()
  expect(parametersOf(classify(pick(4), CONTROLS))).toBeNull()
  expect(parametersOf(classify([page], [page]))).toBeNull()
  expect(parametersOf(classify([page, CONTROLS[3]], [page, CONTROLS[3]]))).toEqual(SELECTION)
})

test('the handle drags the one binding, named by its control, or the selected bindings', () => {
  const labelled = control('k1', { target: 'a:k1', label: 'Level' })
  expect(handleOf(classify([labelled], [labelled]))).toEqual({
    target: { kind: 'control', name: 'k1' },
    text: 'k1',
    tip: 'Drag binding',
    fixed: false,
  })
  expect(handleOf(classify(pick(3, 4), CONTROLS))?.target).toEqual({ kind: 'control', name: 'k4' })
  const several = { target: SELECTION, text: '3 bindings', tip: 'Drag bindings', fixed: false }
  expect(handleOf(classify(pick(0, 3, 4, 7), CONTROLS))).toEqual(several)
})

test('no handle without a binding or for a whole group', () => {
  expect(handleOf(classify(pick(4, 9), CONTROLS))).toBeNull()
  expect(handleOf(classify(pick(0, 1, 2), CONTROLS))).toBeNull()
})

test('a handle is fixed while every binding is pinned', () => {
  const pins = [control('k1', { target: 'a:k1', pinned: true }), control('k2', { target: 'a:k2', pinned: true })]
  expect(handleOf(classify(pins, pins))?.fixed).toBe(true)
  expect(handleOf(classify(pins.slice(0, 1), pins))?.fixed).toBe(true)
  expect(handleOf(classify([pins[0], CONTROLS[3]], [pins[0], CONTROLS[3]]))?.fixed).toBe(false)
})

test('a target is held by kind and name', () => {
  const unsorted = [{ kind: 'group' as const, name: 'g' }]
  expect(holds(unsorted, { kind: 'group', name: 'g' })).toBe(true)
  expect(holds(unsorted, { kind: 'auto', name: 'g' })).toBe(false)
  expect(holds(unsorted, { kind: 'group', name: 'h' })).toBe(false)
})

test('restore counts every selected control the host would change, bound or not', () => {
  const restorable = ['k4', 'k5', 'k8']
  expect(restoring(classify(pick(3, 4, 0), CONTROLS), restorable)).toEqual(pick(3, 4))
  expect(restoring(classify(pick(4), CONTROLS), restorable)).toEqual(pick(4))
  expect(restoring(classify(pick(0, 1), CONTROLS), restorable)).toEqual([])
  expect(restoring(classify(pick(4, 9), CONTROLS), [])).toEqual([])
})
