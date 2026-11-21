import { expect, test } from 'vitest'
import { dragEdit } from '../src/edits'

const GROUP = { group: { key: 'geo1/noise1', auto: false } }

test('a cell dragged onto another control moves its binding', () => {
  expect(dragEdit({ source: 'k1' }, { control: 'k2', insert: true })).toEqual({
    type: 'move',
    source: 'k1',
    control: 'k2',
    insert: true,
  })
})

test('a cell dragged onto itself or onto no control is no edit', () => {
  expect(dragEdit({ source: 'k1' }, { control: 'k1', insert: false })).toBeNull()
  expect(dragEdit({ source: 'k1' }, { control: '', insert: false })).toBeNull()
})

test('a tab dragged onto a control moves its group there', () => {
  expect(dragEdit(GROUP, { control: 'k9', insert: true })).toEqual({
    type: 'group',
    key: 'geo1/noise1',
    auto: false,
    action: 'move',
    control: 'k9',
  })
  expect(dragEdit(GROUP, { control: '', insert: false })).toBeNull()
})
