// The Tweakpane pane the adapter tests run on (happy-dom stands in for the browser): every kind of blade, a folder in a
// folder and a tab of two pages.
import { Pane, type TabPageApi } from 'tweakpane'
import { vi } from 'vitest'
import { tweakpaneAdapter } from '../../src/adapters/tweakpane.ts'

export function create() {
  const object = {
    gain: 0.5,
    steps: 4,
    free: 1,
    on: true,
    shape: 'saw',
    color: '#ff0000',
    name: 'a',
    point: { x: 0, y: 0 },
  }
  const pane = new Pane({ container: document.body.appendChild(document.createElement('div')), title: 'synth' })
  const gain = pane.addBinding(object, 'gain', { min: 0, max: 1, step: 0.01, label: 'Gain' })
  const tone = pane.addFolder({ title: 'Tone' })
  tone.addBinding(object, 'steps', { min: 0, max: 8, step: 1 })
  tone.addBinding(object, 'free')
  tone.addFolder({ title: 'Env' }).addBinding(object, 'on')
  pane.addBinding(object, 'shape', { options: { Sine: 'sine', Saw: 'saw' } })
  pane.addBinding(object, 'color')
  pane.addBinding(object, 'name')
  pane.addBinding(object, 'point')
  pane.addBinding(object, 'on', { readonly: true })
  const fire = vi.fn()
  pane.addButton({ title: 'fire' }).on('click', fire)
  const [mix] = pane.addTab({ pages: [{ title: 'Mix' }, { title: 'Out' }] }).pages as [TabPageApi, TabPageApi]
  mix.addBinding(object, 'free', { min: 0, max: 2, label: 'level' })
  return { pane, object, gain, tone, mix, fire, adapter: tweakpaneAdapter(pane) }
}
