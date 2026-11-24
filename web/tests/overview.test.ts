import { expect, test } from 'vitest'
import { dotsOf, overview } from '../src/overview'
import type { Bound } from '../src/protocol'
import { tonesOf } from '../src/tones'
import { control } from './controls'

function bound(page: number, control: string, color: string): Bound {
  return { page, control, target: 'a:X', label: 'X', color, group: '', auto: false }
}

test('the overview lists the colors of the bound controls page by page', () => {
  const pages = overview([bound(1, 'k1', 'ff0000'), bound(3, 'k2', '0050ff'), bound(4, 'k3', 'ffffff')], 3)
  expect(pages.map((colors) => [...colors])).toEqual([[['k1', 'ff0000']], [], [['k2', '0050ff']]])
})

test('the marks of a page sit on the grid of the profile, lit where a control is bound', () => {
  const controls = [control('k1', { row: 1, column: 3 }), control('b1', { kind: 'button', row: 8, column: 3 })]
  const [first] = dotsOf([...controls, control('display', { kind: 'display' })], [bound(1, 'k1', 'ff0000')], 1)
  expect(first.map(({ control, x, y }) => [control, x, y])).toEqual([
    ['k1', 9, 0],
    ['b1', 9, 24.5],
  ])
  expect(first[0].fill).toBe(tonesOf('ff0000').lit)
  expect(first[1].fill).not.toBe(first[0].fill)
})

test('a control that spans rows or columns covers its cells with the gaps between them; one cell is 3 by 2', () => {
  const controls = [
    control('k1', { row: 1, column: 2 }),
    control('s1', { kind: 'fader', row: 2, column: 2, height: 4 }),
    control('wide', { kind: 'button', row: 2, column: 3, width: 2 }),
    control('big', { kind: 'button', row: 3, column: 3, width: 2, height: 2 }),
  ]
  const [first] = dotsOf(controls, [], 1)
  expect(first.map(({ control, x, y, width, height }) => [control, x, y, width, height])).toEqual([
    ['k1', 4.5, 0, 3, 2],
    ['s1', 4.5, 3.5, 3, 12.5],
    ['wide', 9, 3.5, 7.5, 2],
    ['big', 9, 7, 7.5, 5.5],
  ])
})
