// A scenario setup of the event traces (`spec/trace.py`) on the browser host in this process: the worker side
// (`Server`, `Runtime`, the Python bridge in Pyodide) and the page side (`Client`) joined by a channel that clones each
// message, MIDI through the fake XL3, one plain-object adapter per operator of the setup, a store in memory.
import type { PyodideAPI } from 'pyodide'
import { FakeXl3 } from '../../src/dev/xl3.ts'
import { Client } from '../../src/host/client.ts'
import { AUTOMATIC, FLAGS as DEFAULTS } from '../../src/host/midimap.ts'
import type { Endpoint, Flag, Flags, FromWorker, ToWorker } from '../../src/host/messages.ts'
import { ObjectAdapter } from '../../src/host/objects.ts'
import { createStored, EMPTY } from '../../src/host/store.ts'
import { bridgeOf } from '../../src/host/worker/python.ts'
import { Server, type Boot } from '../../src/host/worker/serve.ts'
import type { ToHost, ToPage } from '../../src/protocol.ts'
import { Clock } from './clock.ts'

// The setup of a scenario (`spec/scenarios.py`): par values by owner, store flags, the answer of the device. The port
// names it lists are those of the fake XL3, which the host finds in automatic mode, as the trace host does.
export interface Setup {
  owners: Record<string, Record<string, number>>
  flags: Partial<Flags>
  answer: number[] | null
}
// One input, `{kind: value}`; `reconnect`: the fake XL3 is unplugged and plugged in again.
export type Step = Record<string, unknown>

// The toggles of the mapper, as `createMidimap` has them.
const FLAGS = Object.keys(DEFAULTS) as Flag[]
const FRAME = 1 / 60

// Two ends: what one posts, the other gets a clone of, after the current task.
function channel(): [Endpoint<ToWorker, FromWorker>, Endpoint<FromWorker, ToWorker>] {
  const page: Endpoint<ToWorker, FromWorker> = { postMessage: (message) => deliver(worker, message), onmessage: null }
  const worker: Endpoint<FromWorker, ToWorker> = { postMessage: (message) => deliver(page, message), onmessage: null }
  return [page, worker]
}

function deliver<Received>(endpoint: Endpoint<unknown, Received>, message: Received): void {
  const data = structuredClone(message)
  queueMicrotask(() => endpoint.onmessage?.(new MessageEvent('message', { data })))
}

function memory() {
  const items = new Map<string, string>()
  return {
    getItem: (key: string) => items.get(key) ?? null,
    setItem: (key: string, value: string) => void items.set(key, value),
    removeItem: (key: string) => void items.delete(key),
  }
}

// One adapter per owner of the setup: float params named as the pars.
function adapters(owners: Setup['owners']): Map<string, ObjectAdapter> {
  return new Map(
    Object.entries(owners).map(([path, values]) => {
      const fields = Object.entries(values).map(([key, value]) => [key, { style: 'float' as const, value }])
      return [path, new ObjectAdapter(path, Object.fromEntries(fields))]
    }),
  )
}

// The flags of the setup; those it does not name are off, as in MemoryStore.
function flagsOf(setup: Setup): Flags {
  return Object.fromEntries(FLAGS.map((flag) => [flag, setup.flags[flag] ?? false])) as Flags
}

// Lets every message in flight arrive, and the promises they start settle.
async function settle(): Promise<void> {
  for (let i = 0; i < 10; i++) await new Promise((resolve) => setTimeout(resolve))
}

export class Player {
  readonly clock = new Clock()
  readonly xl3 = new FakeXl3()
  readonly store = createStored(memory())
  readonly adapters: Map<string, ObjectAdapter>
  readonly client: Client
  // What the worker sent the page: to every page, to the panel alone, the last status.
  readonly sent: { page: ToPage[]; panel: ToPage[]; status: string } = { page: [], panel: [], status: '' }

  // `map`: the map text of the rows of the setup.
  constructor(pyodide: PyodideAPI, archive: Uint8Array, setup: Setup, map: string) {
    const [page, worker] = channel()
    const boot: Boot = async (_, config) => ({
      bridge: bridgeOf(pyodide, archive, config),
      times: { runtime: 0, sources: 0 },
    })
    new Server(worker, boot, this.clock)
    this.xl3.answers = false
    this.store.setState({ ...EMPTY, map })
    this.adapters = adapters(setup.owners)
    const access = async () => this.xl3.access()
    this.client = new Client({ endpoint: page, store: this.store, access, clock: () => this.clock.time })
    this.tap(page)
    this.client.start('', { driver: 'lcxl3', relative: false, ports: AUTOMATIC, flags: flagsOf(setup) })
  }

  // The host starts the device; its answer comes one frame later (`Player` of `spec/trace.py`).
  async start(answer: number[] | null): Promise<void> {
    for (const adapter of this.adapters.values()) this.client.add(adapter)
    this.client.transport.connect({ receive: () => {}, closed: () => {} })
    await this.client.ready
    await this.frame()
    if (answer === null) return
    this.clock.advance(FRAME)
    this.xl3.input.emit(answer, 0)
    await this.frame()
  }

  async play(step: Step): Promise<void> {
    const [kind, value] = Object.entries(step)[0] as [string, never]
    if (kind === 'midi') this.xl3.input.emit(value, 0)
    else if (kind === 'panel') this.client.transport.send(value as ToHost)
    else if (kind === 'drop') this.drop(value)
    else if (kind === 'history') this.client[value as 'undo' | 'redo']()
    else if (kind === 'follow') this.adapters.get(value)?.activate('')
    else if (kind === 'act') this.client.act(value)
    else if (kind === 'wait') this.clock.advance(value)
    else if (kind === 'reconnect') for (const connected of [false, true]) this.xl3.plug(connected)
    else throw new Error(`no browser input for ${kind}`)
    await this.frame()
  }

  private drop(drop: { pars: string[]; owners: string[]; u: number; v: number }): void {
    this.client.drop({ targets: drop.pars, owners: drop.owners }, drop.u, drop.v)
  }

  // The messages in flight arrive, then the frame ends: the host tells the panel what changed.
  private async frame(): Promise<void> {
    await settle()
    this.clock.frames()
    await settle()
  }

  // Keeps what the worker sends, before the client gets it.
  private tap(page: Endpoint<ToWorker, FromWorker>): void {
    const handle = page.onmessage
    page.onmessage = (event) => {
      this.keep(event.data)
      handle?.(event)
    }
  }

  private keep(message: FromWorker): void {
    if (message.kind === 'page' || message.kind === 'panel') this.sent[message.kind].push(message.message)
    else if (message.kind === 'status') this.sent.status = message.status
    else if (message.kind === 'error') throw new Error(message.message)
  }
}
