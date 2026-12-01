// The actions the tab bar offers for a selection, on layer 1 and on a layer where bindings fall through.
import { expect, test } from 'vitest'
import type { ControlState } from '../src/protocol'
import { classify, SELECTION } from '../src/selection'
import { toolsOf, type Context } from '../src/tools'
import { control } from './controls'

const BASE: Context = { shown: 1, restorable: [], unsorted: [], unpinnable: [] }
const X = control('k1', { target: 'a:X', type: 'float', curve: 'Linear.None', group: 'a', color: 'ff8000' })
const Y = control('k2', { target: 'a:Y', type: 'float', group: 'a', changed: true })
const FIRE = control('b1', { kind: 'button', target: 'page.next', type: 'action' })
const AUTO = control('k3', { target: 'b:Z', type: 'float', group: 'b', auto: true })

function tools(picked: ControlState[], context: Partial<Context> = {}, controls = [X, Y, FIRE, AUTO]) {
  return toolsOf(classify(picked, controls), { ...BASE, ...context })
}

test('bindings on the layer shown offer the edits of the map, a curve where it shapes the value, and parameters', () => {
  const found = tools([X, FIRE])
  expect(found.manual).toEqual([X, FIRE])
  expect(found.curving).toEqual([X])
  expect([found.ungroup, found.reset, found.restore, found.clear]).toEqual([true, false, false, true])
  expect(found.parameters).toEqual(SELECTION)
})

test('an action alone opens no parameters; an auto binding takes no map edit', () => {
  expect(tools([FIRE]).parameters).toBeNull()
  expect(tools([AUTO]).manual).toEqual([])
})

test('a whole group has its group part: pin state, pin fit, sort and reset from the host and the values', () => {
  const group = { kind: 'group', name: 'a' } as const
  const found = tools([X, Y], { unsorted: [group], unpinnable: [group] }).group
  expect(found).toEqual({ target: group, pinned: false, pinBlocked: true, sort: true, reset: true })
})

test('bindings that fall through on another layer take no edit; their values still reset to the preset', () => {
  const found = tools([X, Y], { shown: 2 })
  expect(found.group).toBeNull()
  expect([found.manual, found.curving, found.ungroup, found.clear]).toEqual([[], [], false, false])
  expect([found.reset, found.parameters]).toEqual([true, null])
})

test('on another layer its own bindings keep their edits beside those that fall through', () => {
  const own = { ...X, layer: 2 }
  const found = tools([own, FIRE], { shown: 2 }, [own, Y, FIRE, AUTO])
  expect([found.manual, found.clear]).toEqual([[own], true])
})

test('restore shows while the host names a selected control a restore would change', () => {
  expect(tools([], { restorable: [FIRE] }).restore).toBe(true)
})

test('the group button adds bindings of no group to the one group selected with them', () => {
  expect(tools([X, FIRE]).join).toBe('a')
  expect(tools([X, Y]).join).toBeNull()
  expect(tools([FIRE]).join).toBeNull()
})
