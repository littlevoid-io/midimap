// The device of the browser host on the page, where Web MIDI lives (workers have none): lists the port names and opens
// the ports the host asks for, forwards their input with its time on the clock of the host, sends the messages of the
// host and reports a device that was connected or disconnected. Web MIDI with SysEx only: without it, `scan` and `open`
// say why (`note`).

// Asks for Web MIDI with SysEx (a permission prompt on the first call).
export function requestMidi(): Promise<MIDIAccess> {
  if (!('requestMIDIAccess' in navigator)) return Promise.reject(new Error('this browser has none'))
  return navigator.requestMIDIAccess({ sysex: true })
}

// Seconds since the epoch of a time stamp of this page (ms since its time origin): the clock of the worker runtime.
export function clockOf(timeStamp: number): number {
  return (performance.timeOrigin + timeStamp) / 1000
}

// Why no port could open or be listed: Web MIDI with SysEx is not available. Empty when it is.
interface Noted {
  note: string
}

export interface Opened extends Noted {
  connected: boolean
}

// The names of the connected inputs and outputs.
export interface Scanned extends Noted {
  inputs: string[]
  outputs: string[]
}

function connected<Port extends MIDIPort>(ports: ReadonlyMap<string, Port>): Port[] {
  return [...ports.values()].filter((port) => port.state === 'connected')
}

function named<Port extends MIDIPort>(ports: ReadonlyMap<string, Port>, name: string): Port | null {
  return connected(ports).find((port) => port.name === name) ?? null
}

function names(ports: ReadonlyMap<string, MIDIPort>): string[] {
  return connected(ports).map((port) => port.name ?? '')
}

function refused(error: unknown): string {
  return `no Web MIDI with SysEx: ${(error as Error).message}`
}

export class Midi {
  private readonly access: () => Promise<MIDIAccess>
  private readonly receive: (message: number[], time: number) => void
  private readonly changed: () => void
  private readonly clock: (timeStamp: number) => number
  private found: Promise<MIDIAccess> | null = null
  private input: MIDIInput | null = null
  private output: MIDIOutput | null = null
  // The state of each port seen: a change of it (not of its connection) is a device change.
  private readonly states = new Map<string, MIDIPortDeviceState>()

  // `access` gives Web MIDI (`requestMidi`; tests pass a fake), `receive` gets each message with its time, `changed`
  // is called when a device was connected or disconnected.
  constructor(
    access: () => Promise<MIDIAccess>,
    receive: (message: number[], time: number) => void,
    changed: () => void,
    clock: (timeStamp: number) => number = clockOf,
  ) {
    this.access = access
    this.receive = receive
    this.changed = changed
    this.clock = clock
  }

  // The names of the ports of every device, for the host to find its device by.
  async scan(): Promise<Scanned> {
    try {
      const access = await this.request()
      return { inputs: names(access.inputs), outputs: names(access.outputs), note: '' }
    } catch (error) {
      return { inputs: [], outputs: [], note: refused(error) }
    }
  }

  // Opens the input and the output named `ports`, in place of those open; connected when both opened.
  async open(ports: [string, string]): Promise<Opened> {
    this.close()
    let access: MIDIAccess
    try {
      access = await this.request()
    } catch (error) {
      return { connected: false, note: refused(error) }
    }
    const input = named(access.inputs, ports[0])
    const output = named(access.outputs, ports[1])
    if (!input || !output) return { connected: false, note: '' }
    input.onmidimessage = (event) => this.forward(event)
    await Promise.all([input.open(), output.open()])
    this.input = input
    this.output = output
    return { connected: true, note: '' }
  }

  send(messages: number[][]): void {
    for (const message of messages) this.output?.send(message)
  }

  close(): void {
    if (this.input) this.input.onmidimessage = null
    void this.input?.close()
    void this.output?.close()
    this.input = null
    this.output = null
  }

  private request(): Promise<MIDIAccess> {
    this.found ??= this.access().then(
      (access) => this.watch(access),
      (error: unknown) => {
        this.found = null
        throw error
      },
    )
    return this.found
  }

  private watch(access: MIDIAccess): MIDIAccess {
    for (const port of [...access.inputs.values(), ...access.outputs.values()]) this.states.set(port.id, port.state)
    access.onstatechange = (event) => {
      const port = event.port
      if (!port || this.states.get(port.id) === port.state) return
      this.states.set(port.id, port.state)
      this.changed()
    }
    return access
  }

  private forward(event: MIDIMessageEvent): void {
    if (event.data) this.receive(Array.from(event.data), this.clock(event.timeStamp))
  }
}
