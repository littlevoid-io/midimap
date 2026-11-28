// The browser host (`createMidimap`, Python in Pyodide) of one device folder of `src/midimap/devices`, for its layout
// shot (`layouts.ts`): no MIDI port, the store of the fresh browser context, the params of a plain object. On the
// first `state` with controls it binds PARAMS to the first encoders and faders of the profile, one color each; once a
// `state` shows them all colored, `data-bound` is set on the document element, which the shot waits for.
import { createMidimap, type Midimap } from '../../src/host/midimap.ts'
import { ObjectAdapter, type Field } from '../../src/host/objects.ts'
import type { ControlState, ToHost, ToPage } from '../../src/protocol'
import type { Transport, TransportEvents } from '../../src/transport'

// Where the dev server serves the worker, Pyodide and `midimap.zip` (`build/repo.ts`).
const BASE = '/midimap/'
const OWNER = 'noise1'
const KINDS = ['encoder', 'fader']
// The params bound, in profile order: label, color, value.
const PARAMS: [string, string, number][] = [
  ['Speed', 'ff8000', 0.1],
  ['Size', '8000ff', 0.25],
  ['Gain', '00c0ff', 0.4],
  ['Hue', '40d070', 0.55],
  ['Blur', 'ff4060', 0.7],
  ['Mix', '40c0c0', 0.85],
]
const FIELDS: Record<string, Field> = Object.fromEntries(
  PARAMS.map(([label, , value]) => [label, { style: 'float', value }]),
)
// Web MIDI without ports: the device is never found.
const NO_PORTS = { inputs: new Map(), outputs: new Map(), onstatechange: null, sysexEnabled: true }

export class DeviceHost implements Transport {
  private readonly midimap: Midimap
  private readonly adapter = new ObjectAdapter(OWNER, FIELDS)
  // The controls bound, in the order of PARAMS; null: not yet.
  private bound: string[] | null = null

  constructor(device: string) {
    const midi = async () => NO_PORTS as unknown as MIDIAccess
    this.midimap = createMidimap({ base: BASE, device, midi })
    this.midimap.add(this.adapter)
  }

  connect(events: TransportEvents): void {
    this.midimap.transport.connect({
      receive: (message) => {
        this.check(message)
        events.receive(message)
      },
      closed: (reason) => events.closed(reason),
    })
  }

  send(message: ToHost): void {
    this.midimap.transport.send(message)
  }

  disconnect(): void {
    this.midimap.transport.disconnect()
  }

  private check(message: ToPage): void {
    if (message.type !== 'state' || !message.controls.length) return
    if (!this.bound) this.bind(message.controls)
    else if (this.colored(message.controls)) document.documentElement.dataset.bound = ''
  }

  private bind(controls: ControlState[]): void {
    const bound = controls.filter((control) => KINDS.includes(control.kind)).slice(0, PARAMS.length)
    this.bound = bound.map((control) => control.control)
    this.bound.forEach((control, i) => {
      const [label, color] = PARAMS[i]!
      this.midimap.bind([this.adapter.target(label)], control)
      this.send({ type: 'update', target: { kind: 'control', name: control }, properties: { color } })
    })
  }

  private colored(controls: ControlState[]): boolean {
    const colors = new Map(controls.map((control) => [control.control, control.color]))
    return (this.bound ?? []).every((control, i) => colors.get(control) === PARAMS[i]![1])
  }
}
