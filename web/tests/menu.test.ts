// The menu of a control: the actions by source with the action of the control checked, on the layer shown and on the
// Shift layer, and why a control takes none.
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
const state = { actions, layer: 1, shifts: {} }
const button = (fields = {}) => control('b1', { kind: 'button', ...fields })

test('the actions come by source, in the order of the host', () => {
  const menu = menuOf(state, button())
  expect(menu.shown.sections.map((section) => section.source)).toEqual(['Pages', 'Layers', 'Versions'])
  expect(menu.shown.sections[0].choices.map((choice) => choice.label)).toEqual(['Next page', 'Previous page'])
  expect([menu.refusal, menu.shown.clearable, menu.shift.clearable]).toEqual(['', false, false])
})

test('the name of an action is its target after the last colon', () => {
  const names = menuOf(state, button()).shown.sections.flatMap((section) => section.choices.map(({ name }) => name))
  expect(names).toEqual(['page.next', 'page.previous', 'layer.shift', 'version.save'])
})

test('the action of the button and its source are checked; the Shift actions are not', () => {
  const menu = menuOf(state, button({ target: 'scene:version.save' }))
  expect(menu.shown.sections.map((section) => section.checked)).toEqual([false, false, true])
  expect([menu.shown.sections[2].choices[0].checked, menu.shown.checked, menu.shown.clearable]).toEqual([
    true,
    true,
    true,
  ])
  expect([menu.shift.checked, menu.shift.clearable]).toEqual([false, false])
})

test('the Shift action of the button is checked in With Shift, and its Clear is enabled', () => {
  const menu = menuOf({ ...state, shifts: { b1: 'page.previous', b2: 'page.next' } }, button())
  expect(menu.shift.sections.map((section) => section.checked)).toEqual([true, false, false])
  expect(menu.shift.sections[0].choices.map((choice) => choice.checked)).toEqual([false, true])
  expect([menu.shift.checked, menu.shift.clearable, menu.shown.checked]).toEqual([true, true, false])
})

test('a binding that falls through from the base layer is not the action of the layer shown', () => {
  const menu = menuOf({ ...state, layer: 2 }, button({ target: 'page.next', layer: 1 }))
  expect([menu.shown.sections[0].checked, menu.shown.clearable]).toEqual([false, false])
})

test('an encoder, a fader and a pinned button take no action, and say why', () => {
  expect(menuOf(state, control('k1')).refusal).toBe(BUTTONS)
  expect(menuOf(state, control('s1', { kind: 'fader' })).shown.sections).toEqual([])
  expect(menuOf(state, button({ target: 'page.next', pinned: true })).refusal).toBe(PINNED)
})
