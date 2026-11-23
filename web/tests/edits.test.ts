import { expect, test } from 'vitest'
import { dragEdit } from '../src/edits'
import type { Target } from '../src/protocol'

const BINDING: Target = { kind: 'control', name: 'k1' }
const GROUP: Target = { kind: 'group', name: 'geo1/noise1' }

test('a cell dragged onto another control moves its binding', () => {
  expect(dragEdit(BINDING, { control: 'k2', insert: true })).toEqual({
    type: 'act',
    action: 'move',
    target: BINDING,
    control: 'k2',
    insert: true,
    page: 0,
  })
})

test('a cell dragged onto itself or onto no control is no edit', () => {
  expect(dragEdit(BINDING, { control: 'k1', insert: false })).toBeNull()
  expect(dragEdit(BINDING, { control: '', insert: false })).toBeNull()
})

test('a tab dragged onto a control moves its group there, without an insert', () => {
  expect(dragEdit(GROUP, { control: 'k9', insert: true })).toEqual({
    type: 'act',
    action: 'move',
    target: GROUP,
    control: 'k9',
    insert: false,
    page: 0,
  })
  expect(dragEdit(GROUP, { control: '', insert: false })).toBeNull()
})

test('selected bindings dragged onto a control move there, also onto one of their own', () => {
  const selection: Target = { kind: 'selection', name: '' }
  expect(dragEdit(selection, { control: 'k9', insert: true })).toEqual({
    type: 'act',
    action: 'move',
    target: selection,
    control: 'k9',
    insert: false,
    page: 0,
  })
})
