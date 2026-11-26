// `demo.html`: the browser host (`createMapper`) with the panel embedded beside the targets of a plain-object adapter,
// a little-dialkit panel, a lil-gui GUI and a Tweakpane pane. MIDI goes through a fake XL3 (`../xl3.ts`), one device for every demo tab:
// a second tab shows the note of another host. `?midi=web` asks for Web MIDI with SysEx and uses the real device. The
// store is kept in `localStorage` under its own key: a reload shows the map and presets again.
import { createMapper, type Mapper } from '../../host/mapper.ts'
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

function showStore(mapper: Mapper): void {
  const update = () => {
    const { map, files, fields } = mapper.store.getState()
    const rows = map.split('\n').filter(Boolean).length - 1
    const names = Object.keys(files).join(', ') || 'none'
    element('store').textContent = `map: ${rows} rows; files: ${names}\nfields: ${JSON.stringify(fields)}`
  }
  mapper.store.subscribe(update)
  update()
}

function showHistory(undo: string | null, redo: string | null): void {
  Object.assign(element('undo'), { disabled: !undo, title: undo ?? '' })
  Object.assign(element('redo'), { disabled: !redo, title: redo ?? '' })
}

function wire(mapper: Mapper): void {
  element('undo').addEventListener('click', () => mapper.undo())
  element('redo').addEventListener('click', () => mapper.redo())
  element('save').addEventListener('click', () => mapper.save())
  element('bind').addEventListener('submit', (event) => {
    event.preventDefault()
    const [target, control] = ['bind-target', 'bind-control'].map((id) => element<HTMLInputElement>(id).value)
    mapper.bind([target], control)
  })
  const follow = element<HTMLInputElement>('follow')
  follow.addEventListener('change', () => mapper.flag('Followselection', follow.checked))
  element('clear').addEventListener('click', () => {
    mapper.close()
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
const mapper = createMapper({
  key: KEY,
  midi: real ? undefined : async () => xl3.access(),
  events: {
    status: (text) => show('device', `device: ${text}`),
    ports: ([input, output]) => show('ports', input || output ? `ports: ${input}, ${output}` : ''),
    history: showHistory,
    error: (message) => show('error', `error: ${message}`),
  },
})
mapper.add(synth)
const slots = { dialkit: element('dialkit'), lilgui: element('lilgui'), tweakpane: element('tweakpane') }
for (const adapter of mountLibraries(slots, (text) => show('library', text))) mapper.add(adapter)
mountPanel(element('panel'), mapper.transport)
listTargets(element('targets'))
wire(mapper)
showStore(mapper)
if (real) element('device').hidden = true
else showDevice(xl3, element('controls'), element('feedback'))
mapper.ready.then(started, (error: Error) => show('error', `failed: ${error.message}`))
