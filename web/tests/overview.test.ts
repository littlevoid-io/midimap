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

test('the dots of a page sit on the grid of the profile, lit where a control is bound', () => {
  const controls = [control('k1', { row: 1, column: 3 }), control('b1', { kind: 'button', row: 8, column: 3 })]
  const [first] = dotsOf([...controls, control('display', { kind: 'display' })], [bound(1, 'k1', 'ff0000')], 1)
  expect(first.map(({ control, x, y }) => [control, x, y])).toEqual([
    ['k1', 9, 0],
    ['b1', 9, 24.5],
  ])
  expect(first[0].fill).toBe(tonesOf('ff0000').lit)
  expect(first[1].fill).not.toBe(first[0].fill)
})
