// The menu of a control: the actions by source with the action of the control checked, and why a control takes none.
import { expect, test } from 'vitest'
import { BUTTONS, menuOf, PINNED } from '../src/menu'
import type { Assignable } from '../src/protocol'
import { control } from './controls'

const actions: Assignable[] = [
  { target: 'page.next', label: 'Next page', source: 'Pages' },
  { target: 'page.previous', label: 'Previous page', source: 'Pages' },
  { target: 'layer.shift', label: 'Shift Layer', source: 'Layers' },
  { target: 'scene:version.save', label: 'Save', source: 'Versions' },
]
const button = (fields = {}) => control('b1', { kind: 'button', ...fields })

test('the actions come by source, in the order of the host', () => {
  const menu = menuOf({ actions, layer: 1 }, button())
  expect(menu.sections.map((section) => section.source)).toEqual(['Pages', 'Layers', 'Versions'])
  expect(menu.sections[0].choices.map((choice) => choice.label)).toEqual(['Next page', 'Previous page'])
  expect([menu.refusal, menu.clearable]).toEqual(['', false])
})

test('the action of the button and its source are checked; the Shift actions are not', () => {
  const menu = menuOf({ actions, layer: 1 }, button({ target: 'scene:version.save' }))
  expect(menu.sections.map((section) => section.checked)).toEqual([false, false, true])
  expect(menu.sections[2].choices[0].checked).toBe(true)
  expect(menu.shift.some((section) => section.checked)).toBe(false)
  expect(menu.clearable).toBe(true)
})

test('a binding that falls through from the base layer is not the action of the layer shown', () => {
  const menu = menuOf({ actions, layer: 2 }, button({ target: 'page.next', layer: 1 }))
  expect([menu.sections[0].checked, menu.clearable]).toEqual([false, false])
})

test('an encoder, a fader and a pinned button take no action, and say why', () => {
  expect(menuOf({ actions, layer: 1 }, control('k1')).refusal).toBe(BUTTONS)
  expect(menuOf({ actions, layer: 1 }, control('s1', { kind: 'fader' })).sections).toEqual([])
  expect(menuOf({ actions, layer: 1 }, button({ target: 'page.next', pinned: true })).refusal).toBe(PINNED)
})
