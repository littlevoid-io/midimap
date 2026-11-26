// A Launch Control XL 3 without hardware, as Web MIDI on Windows shows it: its ports named as the device names them, so
// the host finds them (`core/detection.py`). Only the DAW port (`PORTS`) answers: the enable of DAW mode and the identity
// request, as the device does (`answers`). It keeps what any of its outputs was sent and sends control input (`move`)
// on the DAW input. Fakes that `share` a channel are one device to several hosts. For the demo and the tests; no real
// port is asked for. The package exports it as `@littlevoid/midimap/testing`: a stand-in for tests and demos, never a
// device.
export const PORTS: [string, string] = ['MIDIIN2 (LCXL3 1 MIDI)', 'MIDIOUT2 (LCXL3 1 MIDI)']
// The other ports, as the device names them on Windows (2026-11-26): the plain port in and out, the DIN outputs.
export const OTHERS = {
  inputs: ['LCXL3 1 MIDI'],
  outputs: ['LCXL3 1 MIDI', 'MIDIOUT3 (LCXL3 1 MIDI)', 'MIDIOUT4 (LCXL3 1 MIDI)'],
}
export const DAW_ON = [0x9f, 0x0c, 0x7f]
export const IDENTITY_REQUEST = [0xf0, 0x7e, 0x7f, 0x06, 0x01, 0xf7]
// The answer of the XL3 to an identity request, as TouchDesigner received it (2026-11-26).
export const IDENTITY = [
  0xf0, 0x7e, 0x00, 0x06, 0x02, 0x00, 0x20, 0x29, 0x48, 0x01, 0x00, 0x01, 0x01, 0x02, 0x0c, 0x1b, 0xf7,
]

class Port {
  readonly id: string
  readonly name: string
  state: MIDIPortDeviceState = 'connected'
  connection: MIDIPortConnectionState = 'closed'

  // `kind`: `in` or `out`; the id is unique among the inputs and outputs, as in Web MIDI.
  constructor(kind: string, name: string) {
    this.id = `${kind}:${name}`
    this.name = name
  }

  async open(): Promise<this> {
    this.connection = 'open'
    return this
  }

  async close(): Promise<this> {
    this.connection = 'closed'
    return this
  }
}

class Input extends Port {
  onmidimessage: ((event: MIDIMessageEvent) => void) | null = null

  emit(message: number[], timeStamp: number): void {
    this.onmidimessage?.({ data: Uint8Array.from(message), timeStamp } as MIDIMessageEvent)
  }
}

class Output extends Port {
  readonly received: (message: number[]) => void

  constructor(name: string, received: (message: number[]) => void) {
    super('out', name)
    this.received = received
  }

  send(message: number[]): void {
    this.received(message)
  }
}

// Ports by id, in the order Web MIDI lists them.
function ports<Kind extends Port>(list: Kind[]): Map<string, Kind> {
  return new Map(list.map((port) => [port.id, port]))
}

// The name of the port open; empty: none.
function openName(ports: Map<string, Port>): string {
  return [...ports.values()].find((port) => port.connection === 'open')?.name ?? ''
}

export class FakeXl3 {
  // The DAW port.
  readonly input = new Input('in', PORTS[0])
  readonly output = new Output(PORTS[1], (message) => this.received(message, true))
  // Every message sent to the device, on any output, in order.
  readonly sent: number[][] = []
  // The DAW port answers the enable of DAW mode and the identity request, a moment later.
  answers = true
  // Called with each message sent to the device.
  listen: (message: number[]) => void = () => {}
  private readonly midi = {
    inputs: ports([new Input('in', OTHERS.inputs[0]!), this.input]),
    outputs: ports([this.other(0), this.output, this.other(1), this.other(2)]),
    onstatechange: null as ((event: MIDIConnectionEvent) => void) | null,
    sysexEnabled: true,
  }
  private channel: BroadcastChannel | null = null

  access(): MIDIAccess {
    return this.midi as unknown as MIDIAccess
  }

  // The names of the input and the output open; empty: none.
  opened(): [string, string] {
    return [openName(this.midi.inputs), openName(this.midi.outputs)]
  }

  // Control input at the device: `status`, controller `number`, `value`.
  move(status: number, number: number, value: number, timeStamp = performance.now()): void {
    this.input.emit([status, number, value], timeStamp)
  }

  // The device is unplugged (false) or plugged in again (true).
  plug(connected: boolean): void {
    for (const port of [...this.midi.inputs.values(), ...this.midi.outputs.values()]) {
      port.state = connected ? 'connected' : 'disconnected'
      this.midi.onstatechange?.({ port } as unknown as MIDIConnectionEvent)
    }
  }

  // Fakes on one `channel` (other tabs, other mappers) are one device: an identity answer reaches each, as the device
  // answers every host on its port. The caller closes the channel.
  share(channel: BroadcastChannel): void {
    this.channel = channel
    channel.onmessage = (event: MessageEvent<number[]>) => this.input.emit(event.data, performance.now())
  }

  // An output other than the DAW port (`OTHERS`): it takes what it is sent, it never answers.
  private other(index: number): Output {
    return new Output(OTHERS.outputs[index]!, (message) => this.received(message, false))
  }

  private received(message: number[], daw: boolean): void {
    this.sent.push(message)
    this.listen(message)
    if (!daw || !this.answers) return
    if (message.join() === DAW_ON.join()) setTimeout(() => this.input.emit(DAW_ON, performance.now()))
    if (message.join() === IDENTITY_REQUEST.join()) setTimeout(() => this.identify())
  }

  private identify(): void {
    this.input.emit(IDENTITY, performance.now())
    this.channel?.postMessage(IDENTITY)
  }
}
