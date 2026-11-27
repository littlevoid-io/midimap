import { expect, test } from 'vitest'
import { run } from '../src/runs'
import { control } from './controls'

function names(found: { control: string }[]): string[] {
  return found.map((one) => one.control)
}

test('a run: the controls of a join on one row and height that follow each other, from the left', () => {
  const row = [
    control('c', { kind: 'button', column: 4, width: 3, join: 'pads' }),
    control('a', { kind: 'button', column: 1, join: 'pads' }),
    control('b', { kind: 'button', column: 2, width: 2, join: 'pads' }),
    control('apart', { kind: 'button', column: 8, join: 'pads' }),
    control('taller', { kind: 'button', column: 7, height: 2, join: 'pads' }),
    control('below', { kind: 'button', row: 2, column: 1, join: 'pads' }),
    control('other', { kind: 'button', column: 9, join: 'other' }),
  ]
  expect(names(run(row[2], row))).toEqual(['a', 'b', 'c'])
  expect(names(run(row[3], row))).toEqual(['apart'])
  expect(names(run(row[4], row))).toEqual(['taller'])
  expect(names(run(row[5], row))).toEqual(['below'])
})

test('a control without a join, or in a run that holds a size, is a run of its own', () => {
  const row = [
    control('solo', { kind: 'button', column: 1, join: 'bar' }),
    control('novation', { kind: 'button', column: 2, join: 'bar', size: 40 }),
    control('k1', { column: 3 }),
    control('k2', { column: 4 }),
  ]
  expect(names(run(row[0], row))).toEqual(['solo'])
  expect(names(run(row[2], row))).toEqual(['k1'])
})
