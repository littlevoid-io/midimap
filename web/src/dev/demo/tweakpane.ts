// The Tweakpane pane of the demo (`lights`) over plain objects: numbers, a boolean, a list, a button, a folder with a
// folder in it and a tab of two pages. The colour and the monitor have no style of the mapper: they show no tab.
import { Pane } from 'tweakpane'

const lights = { intensity: 1, count: 4, shadows: true, mode: 'soft', tint: '#ffcc88' }
const spot = { angle: 30, softness: 0.2 }
const rig = { height: 3, orbit: 0.5 }

export function lightsPane(container: HTMLElement, log: (text: string) => void): Pane {
  const pane = new Pane({ container, title: 'lights' })
  pane.addBinding(lights, 'intensity', { min: 0, max: 2, step: 0.01 }).on('change', (event) => {
    if (event.last) log(`lights intensity ${event.value}`)
  })
  pane.addBinding(lights, 'count', { min: 1, max: 16, step: 1 })
  pane.addBinding(lights, 'shadows')
  pane.addBinding(lights, 'mode', { options: { Hard: 'hard', Soft: 'soft', Area: 'area' } })
  pane.addBinding(lights, 'tint')
  pane.addBinding(lights, 'intensity', { readonly: true, label: 'monitor' })
  pane.addButton({ title: 'flash' }).on('click', () => log('lights flash'))
  const folder = pane.addFolder({ title: 'Spot' })
  folder.addBinding(spot, 'angle', { min: 5, max: 90, step: 1 })
  folder.addFolder({ title: 'Cone' }).addBinding(spot, 'softness', { min: 0, max: 1 })
  const [front, back] = pane.addTab({ pages: [{ title: 'Front' }, { title: 'Back' }] }).pages
  front.addBinding(rig, 'height', { min: 0, max: 10, step: 0.1 })
  back.addBinding(rig, 'orbit', { min: 0, max: 1 })
  return pane
}
