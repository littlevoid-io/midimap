// The panel libraries of the demo, beside the plain-object targets: a little-dialkit panel (`scene`), a lil-gui GUI
// (`camera`) and a Tweakpane pane (`lights`, `tweakpane.ts`) with their adapters. Drag a row or a folder onto the
// midimap panel by its handle or with Alt held; a press in a folder makes it the active owner.
import 'dialkit/vanilla/styles.css'
import '@littlevoid/little-dialkit/styles.css'
import { curve, Panel } from '@littlevoid/little-dialkit'
import GUI from 'lil-gui'
import { dialkitAdapter } from '../../adapters/dialkit.ts'
import { lilGuiAdapter } from '../../adapters/lilgui.ts'
import { tweakpaneAdapter } from '../../adapters/tweakpane.ts'
import type { Adapter } from '../../host/adapter.ts'
import { lightsPane } from './tweakpane.ts'

const SCENE = {
  bloom: {
    radius: curve([12, 0, 100, 0.1], 'cubicIn'),
    samples: [16, 1, 64, 1] as [number, number, number, number],
    on: true,
  },
  color: {
    mode: { type: 'select' as const, options: ['rgb', 'hsl', { value: 'lab', label: 'Lab' }] },
    hue: [0.5, 0, 1, 0.001] as [number, number, number, number],
    tint: '#ff8800',
  },
  shake: { type: 'action' as const },
}

const camera = { speed: 1, fov: 50, wire: false, mode: 'orbit' }
// Sliders added by `add slider`.
const extras: Record<string, number> = {}

// Adds a slider to the folder `Lens` (a new param of the adapter).
function grow(lens: GUI): void {
  const key = `extra${Object.keys(extras).length + 1}`
  extras[key] = 0.5
  lens.add(extras, key, 0, 1, 0.01)
}

function cameraGui(container: HTMLElement, log: (text: string) => void): GUI {
  const gui = new GUI({ container, title: 'camera', width: 300 })
  gui.add(camera, 'speed', 0, 4, 0.01).onChange((value: number) => log(`camera speed ${value}`))
  const lens = gui.addFolder('Lens')
  lens.add(camera, 'fov', 20, 120, 1)
  lens.add(camera, 'wire')
  gui.add(camera, 'mode', ['orbit', 'fly', 'walk'])
  gui.add({ reset: () => log('camera reset') }, 'reset')
  gui.add({ 'add slider': () => grow(lens) }, 'add slider')
  return gui
}

// The elements the libraries mount in.
export interface Slots {
  dialkit: HTMLElement
  lilgui: HTMLElement
  tweakpane: HTMLElement
}

export function mountLibraries(slots: Slots, log: (text: string) => void): Adapter[] {
  const options = { id: 'scene', target: slots.dialkit, actions: { export: false, screenshot: false, record: false } }
  const panel = new Panel('Scene', SCENE, { ...options, onAction: (action) => log(`scene action ${action}`) })
  const lights = tweakpaneAdapter(lightsPane(slots.tweakpane, log))
  return [dialkitAdapter(panel), lilGuiAdapter(cameraGui(slots.lilgui, log)), lights]
}
