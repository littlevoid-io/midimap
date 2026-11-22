import { expect, test } from 'vitest'
import { overview } from '../src/overview'
import type { Bound } from '../src/protocol'

function bound(page: number, control: string, color: string): Bound {
  return { page, control, target: 'a:X', label: 'X', color, group: '', auto: false }
}

test('the overview lists the colors of the bound controls page by page', () => {
  const pages = overview([bound(1, 'k1', 'ff0000'), bound(3, 'k2', '0050ff'), bound(4, 'k3', 'ffffff')], 3)
  expect(pages.map((colors) => [...colors])).toEqual([[['k1', 'ff0000']], [], [['k2', '0050ff']]])
})
