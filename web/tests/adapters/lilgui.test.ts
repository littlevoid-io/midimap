// @vitest-environment happy-dom
// lil-gui builds its GUI in the DOM: happy-dom stands in for the browser.
import GUI from 'lil-gui'
import { expect, test, vi } from 'vitest'
import { internals } from '../../src/adapters/lilgui/controllers.ts'
import { lilGuiAdapter } from '../../src/adapters/lilgui.ts'
import type { Change } from '../../src/host/adapter.ts'
import { dragged } from '../../src/host/drags.ts'

function create() {
  const object = { gain: 0.5, steps: 4, free: 1, on: true, shape: 'saw', color: '#ff0000', name: 'a', fire: vi.fn() }
  const gui = new GUI({ container: document.body.appendChild(document.createElement('div')), title: 'synth' })
  const gain = gui.add(object, 'gain', 0, 1, 0.01).name('Gain')
  const tone = gui.addFolder('Tone')
  tone.add(object, 'steps', 0, 8, 1)
  tone.add(object, 'free')
  tone.addFolder('Env').add(object, 'on')
  gui.add(object, 'shape', { Sine: 'sine', Saw: 'saw' })
  gui.addColor(object, 'color')
  gui.add(object, 'name')
  gui.add(object, 'fire')
  return { gui, object, gain, tone, adapter: lilGuiAdapter(gui) }
}

function frame(): Promise<void> {
  return new Promise((resolve) => requestAnimationFrame(() => resolve()))
}

test('the private fields of the range and the items are where this version keeps them', () => {
  const { gui, gain } = create()
  expect(internals(gain)).toMatchObject({ low: 0, high: 1, step: 0.01 })
  const shape = gui.controllers.find((controller) => controller.property === 'shape')
  expect(shape && internals(shape)).toMatchObject({ values: ['sine', 'saw'], names: ['Sine', 'Saw'] })
})

test('controllers are params, folders owners; numbers without a range, colours and text are left out', () => {
  expect(create().adapter.params()).toEqual([
    { id: 'synth:gain', label: 'Gain', group: '', style: 'float', low: 0, high: 1 },
    { id: 'synth/Tone:steps', label: 'steps', group: 'Tone', style: 'int', low: 0, high: 8 },
    { id: 'synth/Tone/Env:on', label: 'on', group: 'Tone/Env', style: 'toggle' },
    { id: 'synth:shape', label: 'shape', group: '', style: 'menu', options: ['Sine', 'Saw'] },
    { id: 'synth:fire', label: 'fire', group: '', style: 'pulse' },
  ])
})

test('a write sets the value as a user edit does: snapped to the step, onChange called', () => {
  const { adapter, object, gain } = create()
  const changed = vi.fn()
  gain.onChange(changed)
  adapter.write('synth:gain', 0.12345)
  adapter.write('synth/Tone/Env:on', 0)
  adapter.write('synth:shape', 0)
  adapter.write('synth:fire', 1)
  expect([object.gain, object.on, object.shape, object.fire.mock.calls.length]).toEqual([0.12, false, 'sine', 1])
  expect(changed.mock.calls).toEqual([[0.12]])
  expect(['synth:gain', 'synth/Tone/Env:on', 'synth:shape', 'synth:fire'].map(adapter.read, adapter)).toEqual([
    0.12, 0, 0, 0,
  ])
})

test('values and params that change are reported once per frame', async () => {
  const { adapter, gui, object, tone } = create()
  const changes: Change[] = []
  const stop = adapter.watch((change) => changes.push(change))
  object.gain = 0.75
  await frame()
  tone.add(object, 'gain', 0, 2)
  await frame()
  stop()
  gui.controllers[0]?.setValue(0.1)
  await frame()
  expect(changes).toEqual([{ kind: 'values', targets: ['synth:gain'] }, { kind: 'params' }])
})

test('a press in a folder makes it the active owner; Alt drags the row', () => {
  const { adapter, tone } = create()
  adapter.watch(() => {})
  const row = tone.controllers[0]?.domElement as HTMLElement
  row.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, altKey: true }))
  expect([adapter.active(), row.draggable]).toEqual(['synth/Tone', true])
  row.dispatchEvent(new DragEvent('dragstart', { bubbles: true }))
  expect(dragged()).toEqual({ targets: ['synth/Tone:steps'], owners: [] })
  row.dispatchEvent(new DragEvent('dragend', { bubbles: true }))
  expect(dragged()).toBe(null)
})

test('an Alt press or click does not reach the controller', () => {
  const { adapter, object, gui } = create()
  adapter.watch(() => {})
  const toggle = gui.foldersRecursive()[1]?.controllers[0]?.domElement as HTMLElement
  toggle.dispatchEvent(new MouseEvent('click', { bubbles: true, altKey: true }))
  expect(object.on).toBe(true)
})

test('a folder title drags its owner and those inside it from its tab; Alt does not toggle it', () => {
  const { adapter, gui, tone } = create()
  const stop = adapter.watch(() => {})
  tone.$title.dispatchEvent(new PointerEvent('pointermove', { bubbles: true }))
  const overlay = [...document.querySelectorAll<HTMLElement>('midimap-drag')].at(-1) as HTMLElement
  const tab = overlay.shadowRoot?.querySelector('.tab') as HTMLElement
  tab.dispatchEvent(new PointerEvent('pointerenter'))
  tab.dispatchEvent(new DragEvent('dragstart', { bubbles: true }))
  const owners = ['synth/Tone', 'synth/Tone/Env']
  expect([dragged(), tone.domElement.getAttribute('data-midimap-drag')]).toEqual([{ targets: [], owners }, 'ghost'])
  tab.dispatchEvent(new DragEvent('dragend', { bubbles: true }))
  gui.$title.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, altKey: true }))
  gui.$title.dispatchEvent(new MouseEvent('click', { bubbles: true, altKey: true }))
  gui.domElement.dispatchEvent(new DragEvent('dragstart', { bubbles: true }))
  expect(dragged()).toEqual({ targets: [], owners: ['synth', ...owners] })
  expect(gui.$title.getAttribute('aria-expanded')).toBe('true')
  gui.domElement.dispatchEvent(new DragEvent('dragend', { bubbles: true }))
  stop()
})

test('a pressed button reads 1 until the press ends', () => {
  const { adapter, gui } = create()
  const stop = adapter.watch(() => {})
  const fire = gui.controllers.find((controller) => controller.property === 'fire')?.domElement as HTMLElement
  fire.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }))
  expect(adapter.read('synth:fire')).toBe(1)
  window.dispatchEvent(new Event('blur'))
  expect(adapter.read('synth:fire')).toBe(0)
  stop()
})

test('open shows a closed folder and its parents', () => {
  const { adapter, tone } = create()
  tone.close()
  adapter.open?.('synth/Tone/Env')
  expect(tone.$title.getAttribute('aria-expanded')).toBe('true')
})
