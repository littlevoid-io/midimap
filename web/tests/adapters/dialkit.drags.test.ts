// @vitest-environment happy-dom
// Drags from a little-dialkit panel and its active folder: the handle, Alt, folders.
import { expect, test, vi } from 'vitest'
import type { Change } from '../../src/host/adapter.ts'
import { draggedTargets } from '../../src/host/drags.ts'
import { create, grip, mark, rowOf } from './scene.ts'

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
  expect(draggedTargets()).toEqual(['scene/glow:samples'])
  row.dispatchEvent(new DragEvent('dragend', { bubbles: true }))
  expect([draggedTargets(), row.draggable]).toEqual([null, false])
})

test('the handle of a hovered row outlines it and drags its target; the library does not see the press', () => {
  const { adapter } = create()
  const stop = adapter.watch(() => {})
  const row = rowOf('Samples')
  row.dispatchEvent(new PointerEvent('pointermove', { bubbles: true }))
  const handle = grip()
  expect([handle.style.display, mark(row)]).toEqual(['', null])
  handle.dispatchEvent(new PointerEvent('pointerenter'))
  expect(mark(row)).toBe('line')
  handle.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }))
  expect(adapter.active()).toBe('scene/glow')
  handle.dispatchEvent(new DragEvent('dragstart', { bubbles: true }))
  handle.dispatchEvent(new PointerEvent('pointerleave'))
  expect([draggedTargets(), mark(row)]).toEqual([['scene/glow:samples'], 'line'])
  handle.dispatchEvent(new DragEvent('dragend', { bubbles: true }))
  expect([draggedTargets(), mark(row), handle.style.display]).toEqual([null, null, 'none'])
  stop()
})

test('Alt held outlines the hovered row with the grab cursor until it is let go', () => {
  const { adapter } = create()
  const stop = adapter.watch(() => {})
  const row = rowOf('Radius')
  row.dispatchEvent(new PointerEvent('pointermove', { bubbles: true, altKey: true }))
  expect(mark(row)).toBe('grab')
  window.dispatchEvent(new KeyboardEvent('keyup', { key: 'Alt' }))
  expect(mark(row)).toBe(null)
  stop()
})

test('a folder drags the targets Follow maps for it, from its handle or with Alt; it does not toggle', () => {
  const { adapter } = create()
  const stop = adapter.watch(() => {})
  const bar = document.querySelector('[aria-label^="Glow"]') as HTMLElement
  const folder = bar.closest<HTMLElement>('.dialkit-folder') as HTMLElement
  bar.dispatchEvent(new PointerEvent('pointermove', { bubbles: true }))
  grip().dispatchEvent(new PointerEvent('pointerenter'))
  grip().dispatchEvent(new DragEvent('dragstart', { bubbles: true }))
  expect([draggedTargets(), mark(folder)]).toEqual([['scene/glow:samples', 'scene/glow:on'], 'line'])
  grip().dispatchEvent(new DragEvent('dragend', { bubbles: true }))
  bar.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, altKey: true }))
  bar.dispatchEvent(new MouseEvent('click', { bubbles: true, altKey: true }))
  expect([folder.draggable, folder.dataset.open]).toEqual([true, 'true'])
  folder.dispatchEvent(new DragEvent('dragstart', { bubbles: true }))
  expect(draggedTargets()).toEqual(['scene/glow:samples', 'scene/glow:on'])
  folder.dispatchEvent(new DragEvent('dragend', { bubbles: true }))
  const root = document.querySelector('.dialkit-folder-root .dialkit-folder-header-top') as HTMLElement
  root.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, altKey: true }))
  root.closest('.dialkit-folder')?.dispatchEvent(new DragEvent('dragstart', { bubbles: true }))
  expect([draggedTargets(), adapter.active()]).toEqual([['scene:radius', 'scene:shake'], 'scene'])
  stop()
})
