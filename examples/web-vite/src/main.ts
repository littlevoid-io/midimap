import GUI from 'lil-gui'
import { createMidimap, mountPanel } from '@littlevoid/midimap'
import { lilGuiAdapter } from '@littlevoid/midimap/lil-gui'
import { FakeXl3 } from '@littlevoid/midimap/testing'

const params = { size: 0.5, hue: 200, shape: 'circle', visible: true }
const gui = new GUI({ title: 'scene' })
gui.add(params, 'size', 0.1, 1, 0.01)
gui.add(params, 'hue', 0, 360, 1)
gui.add(params, 'shape', ['circle', 'square'])
gui.add(params, 'visible')

// `?fake`: a stand-in XL3 instead of Web MIDI, for a machine without the device.
const fake = new URLSearchParams(location.search).has('fake') ? new FakeXl3() : undefined
const midimap = createMidimap(fake ? { midi: async () => fake.access() } : {})
midimap.add(lilGuiAdapter(gui))
mountPanel(document.getElementById('panel')!, midimap.transport)
midimap.bind(['scene:size'], 'k1')

const stage = document.getElementById('stage')!
function draw(): void {
  stage.style.scale = String(params.size)
  stage.style.background = `hsl(${params.hue} 70% 55%)`
  stage.style.borderRadius = params.shape === 'circle' ? '50%' : '0'
  stage.style.visibility = params.visible ? 'visible' : 'hidden'
  requestAnimationFrame(draw)
}
draw()
