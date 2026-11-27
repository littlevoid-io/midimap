// `demo.html`: the browser host (`createMidimap`) with the panel embedded beside the targets of a plain-object adapter,
// a little-dialkit panel, a lil-gui GUI and a Tweakpane pane. MIDI goes through a fake XL3 (`../xl3.ts`), one device for every demo tab:
// a second tab shows the note of another host. `?midi=web` asks for Web MIDI with SysEx and uses the real device. The
// store is kept in `localStorage` under its own key: a reload shows the map and presets again.
import { createMidimap, type Midimap } from '../../host/midimap.ts'
import { mountPanel } from '../../panel'
import { FakeXl3 } from '../xl3.ts'
import { showDevice } from './device.ts'
import { mountLibraries } from './libraries.ts'
import { listTargets, synth } from './targets.ts'

const KEY = 'midimap-demo'
// The lines of the status: the device, its ports open, the start times, the last error, the last thing a library did.
const lines = { device: '', ports: '', times: '', error: '', library: '' }

function element<Type extends HTMLElement = HTMLElement>(id: string): Type {
  return document.getElementById(id) as Type
}

function show(line: keyof typeof lines, text: string): void {
  lines[line] = text
  element('status').textContent = Object.values(lines).filter(Boolean).join('\n')
}

function showStore(midimap: Midimap): void {
  const update = () => {
    const { map, files, fields } = midimap.store.getState()
    const rows = map.split('\n').filter(Boolean).length - 1
    const names = Object.keys(files).join(', ') || 'none'
    element('store').textContent = `map: ${rows} rows; files: ${names}\nfields: ${JSON.stringify(fields)}`
  }
  midimap.store.subscribe(update)
  update()
}

function showHistory(undo: string | null, redo: string | null): void {
  Object.assign(element('undo'), { disabled: !undo, title: undo ?? '' })
  Object.assign(element('redo'), { disabled: !redo, title: redo ?? '' })
}

function wire(midimap: Midimap): void {
  element('undo').addEventListener('click', () => midimap.undo())
  element('redo').addEventListener('click', () => midimap.redo())
  element('save').addEventListener('click', () => midimap.save())
  element('bind').addEventListener('submit', (event) => {
    event.preventDefault()
    const [target, control] = ['bind-target', 'bind-control'].map((id) => element<HTMLInputElement>(id).value)
    midimap.bind([target], control)
  })
  const follow = element<HTMLInputElement>('follow')
  follow.addEventListener('change', () => midimap.flag('Followselection', follow.checked))
  element('clear').addEventListener('click', () => {
    midimap.close()
    localStorage.removeItem(KEY)
    location.reload()
  })
}

function started(times: object): void {
  const rounded = JSON.stringify(times, (_, value) => (typeof value === 'number' ? Math.round(value) : value))
  show('times', `ready ${performance.now().toFixed(0)} ms after navigation; worker ms: ${rounded}`)
}

const real = new URLSearchParams(location.search).get('midi') === 'web'
const xl3 = new FakeXl3()
xl3.share(new BroadcastChannel('midimap-demo-xl3'))
const midimap = createMidimap({
  key: KEY,
  midi: real ? undefined : async () => xl3.access(),
  events: {
    status: (text) => show('device', `device: ${text}`),
    ports: ([input, output]) => show('ports', input || output ? `ports: ${input}, ${output}` : ''),
    history: showHistory,
    error: (message) => show('error', `error: ${message}`),
  },
})
midimap.add(synth)
const slots = { dialkit: element('dialkit'), lilgui: element('lilgui'), tweakpane: element('tweakpane') }
for (const adapter of mountLibraries(slots, (text) => show('library', text))) midimap.add(adapter)
mountPanel(element('panel'), midimap.transport)
listTargets(element('targets'))
wire(midimap)
showStore(midimap)
if (real) element('device').hidden = true
else showDevice(xl3, element('controls'), element('feedback'))
midimap.ready.then(started, (error: Error) => show('error', `failed: ${error.message}`))
