// @vitest-environment happy-dom
// Drags from a little-dialkit panel and its active folder: the tab, Alt, folders; a press on an action.
import { expect, test, vi } from 'vitest'
import type { Change } from '../../src/host/adapter.ts'
import { dragged } from '../../src/host/drags.ts'
import { create, mark, outlined, rowOf, tab } from './scene.ts'

function carried(target: string) {
  return { targets: [target], owners: [] }
}

test('a press in a folder makes it the active owner', () => {
  const { adapter } = create()
  const changes: Change[] = []
  adapter.watch((change) => changes.push(change))
  rowOf('Mode').dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }))
  expect(adapter.active()).toBe('scene/glow/shape')
  document.querySelector('.little-slot')?.dispatchEvent(new FocusEvent('focusin', { bubbles: true }))
  expect(adapter.active()).toBe('scene')
  expect(changes).toEqual([{ kind: 'active' }, { kind: 'active' }])
})

test('a press with Alt drags the targets of the row; the library does not see it', () => {
  create().adapter.watch(() => {})
  const row = rowOf('Radius')
  const slider = row.querySelector('.little-slider') as HTMLElement
  const pressed = vi.fn()
  slider.addEventListener('pointerdown', pressed)
  slider.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, altKey: true }))
  expect([pressed.mock.calls.length, row.draggable]).toEqual([0, true])
  slider.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }))
  expect(pressed.mock.calls.length).toBe(1)
  expect(row.draggable).toBe(false)
})

test('a drag of a row pressed with Alt carries its target until it ends', () => {
  create().adapter.watch(() => {})
  const row = rowOf('Samples')
  row.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, altKey: true }))
  row.dispatchEvent(new DragEvent('dragstart', { bubbles: true }))
  expect([dragged(), mark(row)]).toEqual([{ targets: ['scene/glow:samples'], owners: [] }, 'ghost'])
  row.dispatchEvent(new DragEvent('dragend', { bubbles: true }))
  expect([dragged(), row.draggable]).toEqual([null, false])
})

test('the tab of a hovered row outlines it and drags its target; the library does not see the press', () => {
  const { adapter } = create()
  const stop = adapter.watch(() => {})
  rowOf('Samples').dispatchEvent(new PointerEvent('pointermove', { bubbles: true }))
  expect(outlined()).toBe(false)
  tab().dispatchEvent(new PointerEvent('pointerenter'))
  expect(outlined()).toBe(true)
  tab().dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }))
  expect(adapter.active()).toBe('scene/glow')
  tab().dispatchEvent(new DragEvent('dragstart', { bubbles: true }))
  tab().dispatchEvent(new PointerEvent('pointerleave', { buttons: 1 }))
  expect([dragged(), outlined()]).toEqual([carried('scene/glow:samples'), true])
  tab().dispatchEvent(new DragEvent('dragend', { bubbles: true }))
  expect([dragged(), outlined()]).toEqual([null, false])
  stop()
})

test('Alt held outlines the hovered row with the grab cursor until it is let go', () => {
  const { adapter } = create()
  const stop = adapter.watch(() => {})
  const row = rowOf('Radius')
  row.dispatchEvent(new PointerEvent('pointermove', { bubbles: true, altKey: true }))
  expect([mark(row), outlined()]).toEqual(['grab', true])
  window.dispatchEvent(new KeyboardEvent('keyup', { key: 'Alt' }))
  expect([mark(row), outlined()]).toEqual([null, false])
  stop()
})

test('a folder drags its owner and those inside it, from its tab or with Alt; it does not toggle', () => {
  const { adapter } = create()
  const stop = adapter.watch(() => {})
  const bar = document.querySelector('[aria-label^="Glow"]') as HTMLElement
  const folder = bar.closest<HTMLElement>('.dialkit-folder') as HTMLElement
  bar.dispatchEvent(new PointerEvent('pointermove', { bubbles: true }))
  tab().dispatchEvent(new PointerEvent('pointerenter'))
  tab().dispatchEvent(new DragEvent('dragstart', { bubbles: true }))
  const glow = { targets: [], owners: ['scene/glow', 'scene/glow/shape'] }
  expect([dragged(), mark(folder)]).toEqual([glow, 'ghost'])
  tab().dispatchEvent(new DragEvent('dragend', { bubbles: true }))
  bar.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, altKey: true }))
  bar.dispatchEvent(new MouseEvent('click', { bubbles: true, altKey: true }))
  expect([folder.draggable, folder.dataset.open]).toEqual([true, 'true'])
  folder.dispatchEvent(new DragEvent('dragstart', { bubbles: true }))
  expect(dragged()).toEqual(glow)
  folder.dispatchEvent(new DragEvent('dragend', { bubbles: true }))
  const root = document.querySelector('.dialkit-folder-root .dialkit-folder-header-top') as HTMLElement
  root.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, altKey: true }))
  root.closest('.dialkit-folder')?.dispatchEvent(new DragEvent('dragstart', { bubbles: true }))
  const all = ['scene', 'scene/glow', 'scene/glow/shape', 'scene/versions']
  expect([dragged(), adapter.active()]).toEqual([{ targets: [], owners: all }, 'scene'])
  stop()
})

test('a pressed action reads 1 until the press ends, as a held button lights its control', () => {
  const { adapter } = create()
  const changes: Change[] = []
  const stop = adapter.watch((change) => changes.push(change))
  rowOf('Shake').dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }))
  expect(adapter.read('scene:shake')).toBe(1)
  window.dispatchEvent(new PointerEvent('pointerup'))
  expect(adapter.read('scene:shake')).toBe(0)
  rowOf('Shake').dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, altKey: true }))
  expect(adapter.read('scene:shake')).toBe(0)
  const shake = { kind: 'values', targets: ['scene:shake'] }
  expect(changes.filter((change) => change.kind === 'values')).toEqual([shake, shake])
  stop()
})
