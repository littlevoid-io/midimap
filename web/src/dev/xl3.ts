// A Launch Control XL 3 without hardware, as Web MIDI shows it: one input and one output, named as the driver names the
// ports. It answers the enable of DAW mode as the device does (`answers`), keeps what it was sent and sends control
// input (`move`). For the demo and the tests; no real port is asked for. The package exports it as
// `@littlevoid/midimap/testing`: a stand-in for tests and demos, never a device.
export const PORTS: [string, string] = ['MIDIIN2 (LCXL3 1 MIDI)', 'MIDIOUT2 (LCXL3 1 MIDI)']
export const DAW_ON = [0x9f, 0x0c, 0x7f]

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
  // The device answers the enable of DAW mode, a moment later.
  answers = true
  // Called with each message sent to the device.
  listen: (message: number[]) => void = () => {}
  private readonly midi = {
    inputs: new Map([[this.input.id, this.input]]),
    outputs: new Map([[this.output.id, this.output]]),
    onstatechange: null as ((event: MIDIConnectionEvent) => void) | null,
    sysexEnabled: true,
  }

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

  private received(message: number[]): void {
    this.sent.push(message)
    this.listen(message)
    if (this.answers && message.join() === DAW_ON.join()) setTimeout(() => this.input.emit(DAW_ON, performance.now()))
  }
}
