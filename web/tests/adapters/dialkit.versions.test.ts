// @vitest-environment happy-dom
// The panel's own controls of a little-dialkit panel (`dialkit/versions.ts`): the version menu, the actions (the action
// row, the previous and next version), and their rows in the toolbar.
import { expect, test, vi } from 'vitest'
import type { Change } from '../../src/host/adapter.ts'
import { dragged } from '../../src/host/drags.ts'
import type { DialKitOptions } from '../../src/adapters/dialkit.ts'
import { create, tab } from './scene.ts'

const VERSION = 'scene:version.active'
const action = (key: string) => `scene:version.${key}`

// happy-dom has no popovers: the versions menu opens one on a new version.
HTMLElement.prototype.showPopover ??= () => {}
HTMLElement.prototype.hidePopover ??= () => {}

// A panel with at least the base and two saved versions, the base selected. DialKit's store keeps the versions of a
// panel id across panels.
function versioned(options: DialKitOptions = {}) {
  const scene = create(undefined, options)
  const { versions } = scene.panel
  versions.add()
  versions.add()
  versions.select(versions.entries[0] as (typeof versions.entries)[number])
  return scene
}

test('the version menu over the versions follows the controls on the root; the actions are apart', () => {
  const { adapter, panel } = versioned()
  const names = panel.versions.entries.map((entry) => entry.name)
  const group = 'Versions'
  expect(adapter.params().at(-1)).toEqual({ id: VERSION, label: 'Version', group, style: 'menu', options: names })
  expect(adapter.actions?.()).toEqual([
    { id: action('save'), label: 'Save', group },
    { id: action('saveAs'), label: 'Save as new version', group },
    { id: action('reset'), label: 'Reset', group },
    { id: action('previous'), label: 'Previous version', group },
    { id: action('next'), label: 'Next version', group },
  ])
  expect(names.length).toBeGreaterThanOrEqual(3)
})

test('the menu selects a version; next and previous step through them, wrapping', () => {
  const { adapter, panel } = versioned()
  const last = panel.versions.entries.length - 1
  adapter.write(VERSION, last)
  expect([adapter.read(VERSION), panel.versions.active.id]).toEqual([last, panel.versions.entries[last]?.id])
  adapter.write(action('next'), 1)
  expect(adapter.read(VERSION)).toBe(0)
  adapter.write(action('previous'), 1)
  adapter.write(action('previous'), 0)
  expect(adapter.read(VERSION)).toBe(last)
})

test('save, save as and reset (asking: `confirm`) run the actions of the panel on a rise only', () => {
  const { adapter, panel } = create(undefined, { unsaved: 'confirm' })
  const calls = (['save', 'saveAs', 'reset'] as const).map((name) => vi.spyOn(panel.actions, name).mockImplementation(() => {}))
  for (const key of ['save', 'saveAs', 'reset']) {
    adapter.write(action(key), 1)
    adapter.write(action(key), 0)
  }
  expect(calls.map((call) => call.mock.calls.length)).toEqual([1, 1, 1])
})

test('a new version changes the params; a selected one the value of the menu', () => {
  const { adapter, panel } = create()
  const changes: Change[] = []
  const stop = adapter.watch((change) => changes.push(change))
  panel.versions.add()
  expect(changes.at(-1)).toEqual({ kind: 'params' })
  changes.length = 0
  panel.versions.select(panel.versions.entries[0] as (typeof panel.versions.entries)[number])
  expect(changes).toContainEqual({ kind: 'values', targets: [VERSION] })
  stop()
})

test('the version button and the action row are rows; the toolbar drags the actions; a press there makes the root active', () => {
  const { adapter } = create()
  const stop = adapter.watch(() => {})
  const button = document.querySelector('.little-version-button') as HTMLElement
  const save = document.querySelector('.little-action-row > button[title^="Save ("]') as HTMLElement
  const toolbar = document.querySelector('.little-toolbar') as HTMLElement
  for (const [element, expected] of [
    [button, { targets: [VERSION], owners: [] }],
    [save, { targets: [action('save')], owners: [] }],
    [toolbar, { targets: ['save', 'saveAs', 'reset', 'previous', 'next'].map(action), owners: [] }],
  ] as const) {
    element.dispatchEvent(new PointerEvent('pointermove', { bubbles: true }))
    tab().dispatchEvent(new PointerEvent('pointerenter'))
    tab().dispatchEvent(new DragEvent('dragstart', { bubbles: true }))
    expect(dragged()).toEqual(expected)
    tab().dispatchEvent(new DragEvent('dragend', { bubbles: true }))
  }
  save.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }))
  expect([adapter.read(action('save')), adapter.active()]).toEqual([1, 'scene'])
  window.dispatchEvent(new PointerEvent('pointerup'))
  stop()
})

// A panel with an edit on its selected version, the base; what the mapper's `next` leaves, and whether it asked.
function leaveEdited(unsaved: DialKitOptions['unsaved']) {
  const { adapter, panel } = versioned({ unsaved })
  const ask = vi.spyOn(panel.prompt, 'ask')
  panel.kit.setValue('glow.samples', 20)
  adapter.write(action('next'), 1)
  return { panel, asked: ask.mock.calls.length > 0 }
}

test('by default the mapper leaves an edited version without asking and drops the edits', () => {
  const { panel, asked } = leaveEdited(undefined)
  expect([asked, panel.versions.active.id === panel.versions.entries[1]?.id]).toEqual([false, true])
  panel.versions.select(panel.versions.entries[0] as (typeof panel.versions.entries)[number])
  expect(panel.kit.getValues().glow.samples).toBe(16)
})

test('`save` saves the edits into the version left; `confirm` asks as the panel does', () => {
  const saved = leaveEdited('save')
  expect([saved.asked, saved.panel.versions.active.id === saved.panel.versions.entries[1]?.id]).toEqual([false, true])
  saved.panel.versions.select(saved.panel.versions.entries[0] as (typeof saved.panel.versions.entries)[number])
  expect(saved.panel.kit.getValues().glow.samples).toBe(20)
  const confirmed = leaveEdited('confirm')
  expect([confirmed.asked, confirmed.panel.versions.active.id]).toEqual([true, null])
})

test('a reset of the mapper discards without asking by default; `save` and `confirm` ask', () => {
  for (const [unsaved, asks] of [[undefined, false], ['save', true], ['confirm', true]] as const) {
    const { adapter, panel } = create(undefined, { unsaved })
    const ask = vi.spyOn(panel.prompt, 'ask')
    panel.kit.setValue('glow.samples', 20)
    adapter.write(action('reset'), 1)
    expect([ask.mock.calls.length > 0, panel.versions.edited]).toEqual([asks, asks])
  }
})
