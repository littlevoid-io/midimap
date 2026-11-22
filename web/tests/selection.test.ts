import { expect, test } from 'vitest'
import type { ControlState } from '../src/protocol'
import { classify } from '../src/selection'
import { control } from './controls'

function bound(name: string, group = '', auto = false): ControlState {
  return control(name, { target: `a:${name}`, group, auto })
}

// Group `g` on k1 to k3, a loose binding on k4, k5 without one, the auto group `/a` on k6 and k7.
const CONTROLS = [
  bound('k1', 'g'),
  bound('k2', 'g'),
  bound('k3', 'g'),
  bound('k4'),
  control('k5'),
  bound('k6', '/a', true),
  bound('k7', '/a', true),
]

function pick(...indices: number[]): ControlState[] {
  return indices.map((index) => CONTROLS[index])
}

test('nothing selected', () => {
  expect(classify([], CONTROLS)).toEqual({ kind: 'none', picked: [], bound: [], group: null, members: [] })
})

test('one control is a control, with its group when it has one', () => {
  expect(classify(pick(3), CONTROLS)).toMatchObject({ kind: 'control', group: null, members: [] })
  expect(classify(pick(4), CONTROLS)).toMatchObject({ kind: 'control', bound: [], group: null })
  expect(classify(pick(1), CONTROLS)).toMatchObject({
    kind: 'control',
    group: { kind: 'group', name: 'g' },
    members: pick(0, 1, 2),
  })
})

test('one control of a group of one stays a control', () => {
  const alone = [bound('k1', 'g')]
  expect(classify(alone, alone).kind).toBe('control')
})

test('every control of a group is the group', () => {
  expect(classify(pick(0, 1, 2), CONTROLS)).toMatchObject({ kind: 'group', group: { kind: 'group', name: 'g' } })
  expect(classify(pick(5, 6), CONTROLS)).toMatchObject({ kind: 'group', group: { kind: 'auto', name: '/a' } })
})

test('a control without a binding beside a whole group leaves it the group', () => {
  expect(classify(pick(0, 1, 2, 4), CONTROLS)).toMatchObject({ kind: 'group', bound: pick(0, 1, 2) })
})

test('part of a group is several controls in that group', () => {
  expect(classify(pick(0, 1), CONTROLS)).toMatchObject({
    kind: 'controls',
    group: { kind: 'group', name: 'g' },
    members: pick(0, 1, 2),
  })
})

test('bindings of several groups, or outside one, are several controls without a group', () => {
  expect(classify(pick(0, 1, 2, 3), CONTROLS)).toMatchObject({ kind: 'controls', group: null, members: [] })
  expect(classify(pick(2, 5), CONTROLS)).toMatchObject({ kind: 'controls', group: null })
  expect(classify(pick(3, 4), CONTROLS)).toMatchObject({ kind: 'controls', group: null })
})

test('a group of the map and the auto group with the same name are two groups', () => {
  const twins = [bound('k1', 'g'), bound('k2', 'g', true)]
  expect(classify(twins, twins)).toMatchObject({ kind: 'controls', group: null })
})
