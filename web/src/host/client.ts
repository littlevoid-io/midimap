// The page side of the browser host: what an app holds (`Midimap`). It talks to the worker over an endpoint, hands the
// panel its messages (`transport`), runs the MIDI ports (`midi.ts`), routes the writes of the host to the adapters
// (`targets.ts`) and keeps what the host keeps (`store.ts`).
import type { Adapter } from './adapter.ts'
import type { Dragged } from './drags.ts'
import { WorkerTransport } from './link.ts'
import type { Config, Endpoint, Flag, FromWorker, Ports, Times, ToWorker } from './messages.ts'
import type { Midimap, MidimapEvents } from './midimap.ts'
import { Midi } from './midi.ts'
import { keep, type StoredStore, type StoredView } from './store.ts'
import { Targets } from './targets.ts'

export interface ClientOptions {
  endpoint: Endpoint<ToWorker, FromWorker>
  store: StoredStore
  access: () => Promise<MIDIAccess>
  events?: Partial<MidimapEvents>
  // Seconds on the clock of the worker of a MIDI time stamp (`clockOf`).
  clock?: (timeStamp: number) => number
  // Ends the worker.
  terminate?: () => void
}

type Handlers = { [Kind in FromWorker['kind']]: (message: Extract<FromWorker, { kind: Kind }>) => void }

export class Client implements Midimap {
  readonly ready: Promise<Times>
  readonly transport: WorkerTransport
  readonly store: StoredView
  private readonly options: ClientOptions
  private readonly targets: Targets
  private readonly midi: Midi
  // Messages before `start`.
  private queue: ToWorker[] | null = []
  private running = false
  private resolve: (times: Times) => void = () => {}
  private reject: (error: Error) => void = () => {}
  private readonly handlers: Handlers = {
    ready: (message) => this.started(message.times),
    page: (message) => this.transport.receive(message.message),
    panel: (message) => this.transport.receive(message.message),
    device: (message) => this.midi.send(message.messages),
    scan: (message) => void this.midi.scan().then((found) => this.post({ kind: 'scanned', id: message.id, ...found })),
    open: (message) => void this.open(message.id, message.ports).catch((error: unknown) => this.failed(String(error))),
    close: () => this.midi.close(),
    ports: (message) => this.options.events?.ports?.(message.ports),
    status: (message) => this.options.events?.status?.(message.status),
    write: (message) => this.targets.write(message.values),
    reveal: (message) => this.targets.reveal(message.owners),
    stored: (message) => keep(this.options.store, message),
    history: (message) => this.options.events?.history?.(message.undo, message.redo),
    error: (message) => this.failed(message.message),
  }

  constructor(options: ClientOptions) {
    this.options = options
    this.store = options.store
    this.ready = new Promise((resolve, reject) => {
      this.resolve = resolve
      this.reject = reject
    })
    const post = (message: ToWorker) => this.post(message)
    this.transport = new WorkerTransport(post, this)
    this.targets = new Targets(post)
    const receive = (message: number[], time: number) => post({ kind: 'midi', message, time })
    this.midi = new Midi(options.access, receive, () => post({ kind: 'reconnect' }), options.clock)
    options.endpoint.onmessage = (event) => this.handle(event.data)
  }

  // Starts the host on what the store keeps and the params of the adapters; the messages before go out after it.
  start(base: string, config: Pick<Config, 'driver' | 'relative' | 'ports' | 'flags'>): void {
    const { endpoint, store } = this.options
    const full = { ...config, stored: store.getState(), params: this.targets.params(), active: this.targets.active() }
    endpoint.postMessage({ kind: 'start', base, config: full })
    for (const message of this.queue ?? []) endpoint.postMessage(message)
    this.queue = null
  }

  handle(message: FromWorker): void {
    ;(this.handlers[message.kind] as (message: FromWorker) => void)(message)
  }

  add(adapter: Adapter): () => void {
    return this.targets.add(adapter)
  }

  drag(items: Dragged | null): void {
    this.post({ kind: 'drag', items })
  }

  point(u: number, v: number): void {
    this.post({ kind: 'point', u, v })
  }

  drop(items: Dragged, u: number, v: number): void {
    this.post({ kind: 'drop', items, u, v })
  }

  bind(targets: string[], control: string): void {
    this.post({ kind: 'bind', targets, control })
  }

  act(action: string): void {
    this.post({ kind: 'act', action })
  }

  undo(): void {
    this.post({ kind: 'history', step: 'undo' })
  }

  redo(): void {
    this.post({ kind: 'history', step: 'redo' })
  }

  flag(name: Flag, value: boolean): void {
    this.post({ kind: 'flag', name, value })
  }

  save(): void {
    this.post({ kind: 'save' })
  }

  close(): void {
    this.midi.close()
    this.transport.close('midimap is closed')
    this.options.endpoint.onmessage = null
    this.options.terminate?.()
  }

  private post(message: ToWorker): void {
    if (this.queue) this.queue.push(message)
    else this.options.endpoint.postMessage(message)
  }

  private async open(id: number, ports: Ports): Promise<void> {
    this.post({ kind: 'opened', id, ...(await this.midi.open(ports)) })
  }

  private started(times: Times): void {
    this.running = true
    this.resolve(times)
  }

  private failed(message: string): void {
    this.options.events?.error?.(message)
    if (!this.running) this.reject(new Error(message))
  }
}
