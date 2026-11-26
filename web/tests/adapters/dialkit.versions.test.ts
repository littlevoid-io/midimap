// @vitest-environment happy-dom
// The panel's own controls of a little-dialkit panel (`dialkit/versions.ts`): the version menu, the action row, the
// previous and next version, and their rows in the toolbar.
import { expect, test, vi } from 'vitest'
import type { Change } from '../../src/host/adapter.ts'
import { dragged } from '../../src/host/drags.ts'
import type { DialKitOptions } from '../../src/adapters/dialkit.ts'
import { create, tab } from './scene.ts'

const VERSION = 'scene/versions:version'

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

test('the folder `versions` holds the version menu over the versions and the pulses, after the controls', () => {
  const { adapter, panel } = versioned()
  const names = panel.versions.entries.map((entry) => entry.name)
  const group = 'Versions'
  expect(adapter.params().slice(-6)).toEqual([
    { id: VERSION, label: 'Version', group, style: 'menu', options: names },
    ...['save', 'duplicate', 'reset', 'previous', 'next'].map((key) => expect.objectContaining({ id: `scene/versions:${key}`, style: 'pulse' })),
  ])
  expect(names.length).toBeGreaterThanOrEqual(3)
})

test('the menu selects a version; next and previous step through them, wrapping', () => {
  const { adapter, panel } = versioned()
  const last = panel.versions.entries.length - 1
  adapter.write(VERSION, last)
  expect([adapter.read(VERSION), panel.versions.active.id]).toEqual([last, panel.versions.entries[last]?.id])
  adapter.write('scene/versions:next', 1)
  expect(adapter.read(VERSION)).toBe(0)
  adapter.write('scene/versions:previous', 1)
  adapter.write('scene/versions:previous', 0)
  expect(adapter.read(VERSION)).toBe(last)
})

test('save, duplicate and reset (asking: `confirm`) run the actions of the panel on a rise only', () => {
  const { adapter, panel } = create(undefined, { unsaved: 'confirm' })
  const calls = (['save', 'saveAs', 'reset'] as const).map((name) => vi.spyOn(panel.actions, name).mockImplementation(() => {}))
  for (const key of ['save', 'duplicate', 'reset']) {
    adapter.write(`scene/versions:${key}`, 1)
    adapter.write(`scene/versions:${key}`, 0)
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

test('the version button and the action row are rows; the toolbar drags the folder; a press there makes it active', () => {
  const { adapter } = create()
  const stop = adapter.watch(() => {})
  const button = document.querySelector('.little-version-button') as HTMLElement
  const save = document.querySelector('.little-action-row > button[title^="Save ("]') as HTMLElement
  const toolbar = document.querySelector('.little-toolbar') as HTMLElement
  for (const [element, expected] of [
    [button, { targets: [VERSION], owners: [] }],
    [save, { targets: ['scene/versions:save'], owners: [] }],
    [toolbar, { targets: [], owners: ['scene/versions'] }],
  ] as const) {
    element.dispatchEvent(new PointerEvent('pointermove', { bubbles: true }))
    tab().dispatchEvent(new PointerEvent('pointerenter'))
    tab().dispatchEvent(new DragEvent('dragstart', { bubbles: true }))
    expect(dragged()).toEqual(expected)
    tab().dispatchEvent(new DragEvent('dragend', { bubbles: true }))
  }
  save.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }))
  expect([adapter.read('scene/versions:save'), adapter.active()]).toEqual([1, 'scene/versions'])
  window.dispatchEvent(new PointerEvent('pointerup'))
  stop()
})

// A panel with an edit on its selected version, the base; what the mapper's `next` leaves, and whether it asked.
function leaveEdited(unsaved: DialKitOptions['unsaved']) {
  const { adapter, panel } = versioned({ unsaved })
  const ask = vi.spyOn(panel.prompt, 'ask')
  panel.kit.setValue('glow.samples', 20)
  adapter.write('scene/versions:next', 1)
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
    adapter.write('scene/versions:reset', 1)
    expect([ask.mock.calls.length > 0, panel.versions.edited]).toEqual([asks, asks])
  }
})
