// A Launch Control XL 3 without hardware, as Web MIDI shows it: one input and one output, named as the driver names the
// ports. It answers the enable of DAW mode and the identity request as the device does (`answers`), keeps what it was
// sent and sends control input (`move`). Fakes that `share` a channel are one device to several hosts. For the demo and
// the tests; no real port is asked for. The package exports it as `@littlevoid/midimap/testing`: a stand-in for tests
// and demos, never a device.
export const PORTS: [string, string] = ['MIDIIN2 (LCXL3 1 MIDI)', 'MIDIOUT2 (LCXL3 1 MIDI)']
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

  constructor(id: string, name: string) {
    this.id = id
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

  constructor(id: string, name: string, received: (message: number[]) => void) {
    super(id, name)
    this.received = received
  }

  send(message: number[]): void {
    this.received(message)
  }
}

export class FakeXl3 {
  readonly input = new Input('in', PORTS[0])
  readonly output = new Output('out', PORTS[1], (message) => this.received(message))
  // Every message sent to the device, in order.
  readonly sent: number[][] = []
  // The device answers the enable of DAW mode and the identity request, a moment later.
  answers = true
  // Called with each message sent to the device.
  listen: (message: number[]) => void = () => {}
  private readonly midi = {
    inputs: new Map([[this.input.id, this.input]]),
    outputs: new Map([[this.output.id, this.output]]),
    onstatechange: null as ((event: MIDIConnectionEvent) => void) | null,
    sysexEnabled: true,
  }
  private channel: BroadcastChannel | null = null

  access(): MIDIAccess {
    return this.midi as unknown as MIDIAccess
  }

  // Control input at the device: `status`, controller `number`, `value`.
  move(status: number, number: number, value: number, timeStamp = performance.now()): void {
    this.input.emit([status, number, value], timeStamp)
  }

  // The device is unplugged (false) or plugged in again (true).
  plug(connected: boolean): void {
    for (const port of [this.input, this.output]) {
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

  private received(message: number[]): void {
    this.sent.push(message)
    this.listen(message)
    if (!this.answers) return
    if (message.join() === DAW_ON.join()) setTimeout(() => this.input.emit(DAW_ON, performance.now()))
    if (message.join() === IDENTITY_REQUEST.join()) setTimeout(() => this.identify())
  }

  private identify(): void {
    this.input.emit(IDENTITY, performance.now())
    this.channel?.postMessage(IDENTITY)
  }
}
