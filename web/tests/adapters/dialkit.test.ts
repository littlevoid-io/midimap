// @vitest-environment happy-dom
// little-dialkit builds its panel in the DOM: happy-dom stands in for the browser.
import { curve, Panel } from '@littlevoid/little-dialkit'
import { DialStore } from 'dialkit/vanilla'
import { expect, test, vi } from 'vitest'
import { dialkitAdapter } from '../../src/adapters/dialkit.ts'
import type { Change } from '../../src/host/adapter.ts'
import { draggedTargets } from '../../src/host/drags.ts'

const CONFIG = {
  radius: curve([12, 0, 100, 0.5], 'cubicIn'),
  glow: {
    samples: [16, 1, 64, 1] as [number, number, number, number],
    on: true,
    shape: { mode: { type: 'select' as const, options: ['box', { value: 'gauss', label: 'Gauss' }] } },
  },
  tint: '#ff8800',
  shake: { type: 'action' as const },
}

let panel: Panel<typeof CONFIG> | undefined

// A new panel in place of the one before, at its defaults: DialKit's store keeps the values of a panel id.
function create(onAction = (action: string) => void action) {
  panel?.destroy()
  localStorage.clear()
  const target = document.body.appendChild(document.createElement('div'))
  const created = new Panel('Scene', CONFIG, { id: 'scene', target, onAction })
  created.kit.resetValues()
  panel = created
  return { adapter: dialkitAdapter(created), panel: created }
}

function rowOf(label: string): HTMLElement {
  const rows = [...document.querySelectorAll<HTMLElement>('.little-row')]
  return rows.find((row) => row.textContent?.includes(label)) as HTMLElement
}

test('the controls are params, folders owners; colours are left out', () => {
  expect(create().adapter.params()).toEqual([
    { id: 'scene:radius', label: 'Radius', group: '', style: 'float', low: 0, high: 100 },
    { id: 'scene/glow:samples', label: 'Samples', group: 'Glow', style: 'int', low: 1, high: 64 },
    { id: 'scene/glow:on', label: 'On', group: 'Glow', style: 'toggle' },
    { id: 'scene/glow/shape:mode', label: 'Mode', group: 'Glow/Shape', style: 'menu', options: ['box', 'Gauss'] },
    { id: 'scene:shake', label: 'Shake', group: '', style: 'pulse' },
  ])
})

test('a write sets the value as the panel does: snapped to the step; a curve slider keeps its curve', () => {
  const { adapter, panel } = create()
  adapter.write('scene:radius', 33.3)
  adapter.write('scene/glow:on', 0)
  adapter.write('scene/glow/shape:mode', 1)
  expect(panel.kit.getValues().radius).toEqual({ value: 33.5, curve: 'cubicIn' })
  expect(['scene:radius', 'scene/glow:on', 'scene/glow/shape:mode'].map((id) => adapter.read(id))).toEqual([33.5, 0, 1])
  expect(panel.kit.getValues().glow.shape.mode).toBe('gauss')
})

test('a pulse fires the action of the panel', () => {
  const onAction = vi.fn()
  const { adapter } = create(onAction)
  adapter.write('scene:shake', 1)
  adapter.write('scene:shake', 0)
  expect(onAction.mock.calls).toEqual([['shake']])
})

test('an edit on the panel and new controls are reported', () => {
  const { adapter, panel } = create()
  const changes: Change[] = []
  adapter.watch((change) => changes.push(change))
  DialStore.updateValue('scene', 'glow.samples', 20)
  panel.kit.updateConfig({ ...CONFIG, extra: [0.5, 0, 1] } as typeof CONFIG)
  expect(changes).toEqual([{ kind: 'values', targets: ['scene/glow:samples'] }, { kind: 'params' }])
  expect(adapter.params().at(-1)?.id).toBe('scene:extra')
})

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

test('open shows a closed folder and its parents', () => {
  const { adapter } = create()
  const header = document.querySelector<HTMLElement>('[aria-label^="Glow"]') as HTMLElement
  header.click()
  expect(header.closest<HTMLElement>('.dialkit-folder')?.dataset.open).toBe('false')
  adapter.open?.('scene/glow/shape')
  expect(header.closest<HTMLElement>('.dialkit-folder')?.dataset.open).toBe('true')
})
