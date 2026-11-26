// @vitest-environment happy-dom
// Tweakpane builds its pane in the DOM: happy-dom stands in for the browser.
import { ButtonApi, Pane, SliderInputBindingApi, type FolderApi } from 'tweakpane'
import { expect, test, vi } from 'vitest'
import { stepOf } from '../../src/adapters/tweakpane/blades.ts'
import { tweakpaneAdapter } from '../../src/adapters/tweakpane.ts'
import type { Change } from '../../src/host/adapter.ts'
import { dragged } from '../../src/host/drags.ts'
import { create } from './pane.ts'
import { tab } from './scene.ts'

function frame(): Promise<void> {
  return new Promise((resolve) => requestAnimationFrame(() => resolve()))
}

test('the private field of the step is where this version keeps it', () => {
  expect(stepOf(create().gain as SliderInputBindingApi)).toMatchObject({ step: 0.01, origin: 0.5 })
})

test('bindings and buttons are params, folders and pages owners; the rest is left out', () => {
  expect(create().adapter.params()).toEqual([
    { id: 'synth:gain', label: 'Gain', group: '', style: 'float', low: 0, high: 1 },
    { id: 'synth/Tone:steps', label: 'steps', group: 'Tone', style: 'int', low: 0, high: 8 },
    { id: 'synth/Tone/Env:on', label: 'on', group: 'Tone/Env', style: 'toggle' },
    { id: 'synth:shape', label: 'shape', group: '', style: 'menu', options: ['Sine', 'Saw'] },
    { id: 'synth:fire', label: 'fire', group: '', style: 'pulse' },
    { id: 'synth/Mix:free', label: 'level', group: 'Mix', style: 'float', low: 0, high: 2 },
  ])
})

test('a write sets the value as a user edit does: snapped to the step, change handlers called', () => {
  const { adapter, object, gain, fire } = create()
  const changed = vi.fn()
  gain.on('change', (event) => changed(event.value, event.last))
  adapter.write('synth:gain', 0.12345)
  adapter.write('synth/Tone/Env:on', 0)
  adapter.write('synth:shape', 0)
  adapter.write('synth:fire', 1)
  expect([object.gain, object.on, object.shape, fire.mock.calls.length]).toEqual([0.12, false, 'sine', 1])
  expect(changed.mock.calls).toEqual([[0.12, false]])
  expect(['synth:gain', 'synth/Tone/Env:on', 'synth:shape', 'synth:fire'].map(adapter.read, adapter)).toEqual([
    0.12, 0, 0, 0,
  ])
  expect(() => adapter.write('synth:shape', 2)).toThrow('no option')
})

test('values and params that change are reported once per frame', async () => {
  const { adapter, pane, object, tone } = create()
  const changes: Change[] = []
  const stop = adapter.watch((change) => changes.push(change))
  object.gain = 0.75
  await frame()
  tone.addBinding(object, 'gain', { min: 0, max: 2 })
  await frame()
  stop()
  pane.refresh()
  object.gain = 0.1
  await frame()
  expect(changes).toEqual([{ kind: 'values', targets: ['synth:gain'] }, { kind: 'params' }])
})

test('a press in a folder or page makes it the active owner; Alt drags the row', () => {
  const { adapter, tone, mix } = create()
  adapter.watch(() => {})
  const row = tone.children[0]?.element as HTMLElement
  row.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, altKey: true }))
  expect([adapter.active(), row.draggable]).toEqual(['synth/Tone', true])
  row.dispatchEvent(new DragEvent('dragstart', { bubbles: true }))
  expect(dragged()).toEqual({ targets: ['synth/Tone:steps'], owners: [] })
  row.dispatchEvent(new DragEvent('dragend', { bubbles: true }))
  expect(dragged()).toBe(null)
  mix.controller.itemController.view.buttonElement.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }))
  expect(adapter.active()).toBe('synth/Mix')
})

test('an Alt click does not reach the checkbox', () => {
  const { adapter, object, tone } = create()
  adapter.watch(() => {})
  const env = tone.children[2] as FolderApi
  const checkbox = env.element.querySelector('input') as HTMLInputElement
  checkbox.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, altKey: true }))
  expect([object.on, checkbox.checked]).toEqual([true, true])
})

test('a folder title drags its owner and those inside it from its tab; Alt does not toggle it', () => {
  const { adapter, pane, tone } = create()
  const stop = adapter.watch(() => {})
  const [title, root] = [tone.controller.view.buttonElement, pane.controller.view.buttonElement]
  title.dispatchEvent(new PointerEvent('pointermove', { bubbles: true }))
  tab().dispatchEvent(new PointerEvent('pointerenter'))
  tab().dispatchEvent(new DragEvent('dragstart', { bubbles: true }))
  const owners = ['synth/Tone', 'synth/Tone/Env']
  expect([dragged(), tone.element.getAttribute('data-midimap-drag')]).toEqual([{ targets: [], owners }, 'ghost'])
  tab().dispatchEvent(new DragEvent('dragend', { bubbles: true }))
  root.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, altKey: true }))
  root.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, altKey: true }))
  pane.element.dispatchEvent(new DragEvent('dragstart', { bubbles: true }))
  expect(dragged()).toEqual({ targets: [], owners: ['synth', ...owners, 'synth/Mix'] })
  expect(pane.expanded).toBe(true)
  pane.element.dispatchEvent(new DragEvent('dragend', { bubbles: true }))
  stop()
})

test('a pressed button reads 1 until the press ends', () => {
  const { adapter, pane } = create()
  const stop = adapter.watch(() => {})
  const button = pane.children.find((blade) => blade instanceof ButtonApi) as ButtonApi
  button.controller.buttonController.view.buttonElement.dispatchEvent(
    new PointerEvent('pointerdown', { bubbles: true }),
  )
  expect(adapter.read('synth:fire')).toBe(1)
  window.dispatchEvent(new Event('blur'))
  expect(adapter.read('synth:fire')).toBe(0)
  stop()
})

test('open shows a closed folder and its parents; it selects a page', () => {
  const { adapter, tone, mix } = create()
  tone.expanded = false
  adapter.open?.('synth/Tone/Env')
  expect(tone.expanded).toBe(true)
  adapter.open?.('synth/Out')
  expect(mix.selected).toBe(false)
  adapter.open?.('synth/Mix')
  expect(mix.selected).toBe(true)
})

test('a pane without a title needs a name', () => {
  expect(() => tweakpaneAdapter(new Pane())).toThrow('needs a name')
  expect(tweakpaneAdapter(new Pane(), 'fx').params()).toEqual([])
})
