// The preset actions of the page: which are enabled, and the messages they send; the presets of the state; the mode
// switch.
import { beforeEach, expect, test, vi } from 'vitest'
import { enabled } from '../src/presets'
import type { Snapshot } from '../src/protocol'
import { send } from '../src/state/host'
import { update } from '../src/state/map'
import { switchMode } from '../src/state/mode'
import * as presets from '../src/state/presets'

vi.mock('../src/state/host', () => ({ send: vi.fn() }))
const STATE: Snapshot = {
  type: 'state',
  controls: [],
  page: 1,
  pages: 1,
  selected: [],
  status: 'ready',
  device: '',
  mode: 'edit',
  editDrive: true,
  draft: false,
  presets: ['intro', 'outro'],
  preset: 'intro',
  differs: true,
  note: '',
}
const INTRO = { kind: 'preset', name: 'intro' }

beforeEach(() => {
  vi.mocked(send).mockClear()
  update(STATE)
})

test('New is always enabled; Rename and Delete need a current preset; Save and Reset also a difference', () => {
  const all = { create: true, rename: true, save: true, reset: true, remove: true }
  expect(enabled('intro', true)).toEqual(all)
  expect(enabled('intro', false)).toEqual({ ...all, save: false, reset: false })
  expect(enabled('', true)).toEqual({ create: true, rename: false, save: false, reset: false, remove: false })
})

test('the enabled actions follow the state of the host', () => {
  expect(presets.actions.value.save).toBe(true)
  update({ ...STATE, differs: false })
  expect(presets.actions.value).toMatchObject({ save: false, reset: false, remove: true })
})

test('the names and the current preset come with the state; the live state is the empty name', () => {
  expect([presets.presets.value, presets.current.value]).toEqual([['intro', 'outro'], 'intro'])
  update({ ...STATE, presets: ['intro', 'outro', 'preset3'], preset: '' })
  expect([presets.presets.value, presets.current.value]).toEqual([['intro', 'outro', 'preset3'], ''])
  expect(presets.actions.value).toEqual({ create: true, rename: false, save: false, reset: false, remove: false })
})

test('any preset can be copied or deleted by name; a pick of the live state recalls the empty name', () => {
  presets.duplicatePreset('outro')
  presets.removePreset('outro')
  presets.recall('')
  const act = { type: 'act', control: '', insert: false }
  expect(vi.mocked(send).mock.calls.map(([message]) => message)).toEqual([
    { ...act, action: 'add', target: { kind: 'preset', name: 'outro' } },
    { ...act, action: 'remove', target: { kind: 'preset', name: 'outro' } },
    { ...act, action: 'recall', target: { kind: 'preset', name: '' } },
  ])
})

test('save and reset act on the current preset; a pick recalls by name', () => {
  presets.savePreset()
  presets.resetPreset()
  presets.recall('outro')
  const act = { type: 'act', control: '', insert: false }
  expect(vi.mocked(send).mock.calls.map(([message]) => message)).toEqual([
    { ...act, action: 'save', target: INTRO },
    { ...act, action: 'reset', target: INTRO },
    { ...act, action: 'recall', target: { kind: 'preset', name: 'outro' } },
  ])
})

test('New adds a preset and opens the name field for it; a rename names the current preset', () => {
  presets.createPreset()
  expect(send).toHaveBeenLastCalledWith({
    type: 'act',
    action: 'add',
    target: { kind: 'preset', name: '' },
    control: '',
    insert: false,
  })
  expect(presets.naming.value).toBe(true)
  presets.renamePreset('verse')
  expect(send).toHaveBeenLastCalledWith({ type: 'update', target: INTRO, properties: { name: 'verse' } })
})

test('the mode switch asks the host for the mode', () => {
  switchMode('perform')
  expect(send).toHaveBeenCalledWith({ type: 'switch', mode: 'perform' })
})
