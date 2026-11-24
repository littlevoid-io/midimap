// The page's side of the mapper: the same calls whether it runs on the page (main thread) or in a worker.
import type { Frame, FromThread, Report, Steps, ToThread } from './messages.ts'
import { startMapper } from './runtime.ts'
import { Thread } from './thread.ts'

export interface Ready {
  steps: Steps
  // The bytes that start the device.
  start: number[]
  // Time from navigation start until the mapper takes its first event (ms).
  at: number
}

export interface Port {
  readonly ready: Promise<Ready>
  send: (message: number[]) => void
  // A flush, once per animation frame; its frame arrives at `listen`.
  frame: () => void
  // The next frame has every state (a device was connected).
  forget: () => void
  bench: (seconds: number, rate: number) => Promise<Report>
  listen: (handler: (frame: Frame) => void) => void
}

export class PagePort implements Port {
  readonly ready: Promise<Ready>
  private thread: Thread | null = null
  private handler: (frame: Frame) => void = () => {}

  constructor(base: string) {
    this.ready = startMapper(base).then(({ mapper, steps }) => {
      this.thread = new Thread(mapper)
      return { steps, start: mapper.start(), at: performance.now() }
    })
  }

  send(message: number[]): void {
    this.thread?.receive(message)
  }

  frame(): void {
    if (this.thread !== null) this.handler(this.thread.flush())
  }

  forget(): void {
    this.thread?.forget()
  }

  bench(seconds: number, rate: number): Promise<Report> {
    if (this.thread === null) throw new Error('bench before ready')
    return this.thread.bench(seconds, rate)
  }

  listen(handler: (frame: Frame) => void): void {
    this.handler = handler
  }
}

export class WorkerPort implements Port {
  readonly ready: Promise<Ready>
  private readonly worker = new Worker(new URL('./worker.ts', import.meta.url), { type: 'module' })
  private handler: (frame: Frame) => void = () => {}
  private reported: (report: Report) => void = () => {}
  private started: (ready: Ready) => void = () => {}
  private failed: (error: Error) => void = () => {}

  constructor(base: string) {
    this.ready = new Promise((resolve, reject) => {
      this.started = resolve
      this.failed = reject
    })
    this.worker.onmessage = (event: MessageEvent<FromThread>) => this.handle(event.data)
    this.post({ kind: 'start', base })
  }

  send(message: number[]): void {
    this.post({ kind: 'receive', message })
  }

  frame(): void {
    this.post({ kind: 'flush' })
  }

  forget(): void {
    this.post({ kind: 'forget' })
  }

  bench(seconds: number, rate: number): Promise<Report> {
    this.post({ kind: 'bench', seconds, rate })
    return new Promise((resolve) => (this.reported = resolve))
  }

  listen(handler: (frame: Frame) => void): void {
    this.handler = handler
  }

  private post(message: ToThread): void {
    this.worker.postMessage(message)
  }

  private handle(message: FromThread): void {
    if (message.kind === 'ready') this.started({ steps: message.steps, start: message.start, at: performance.now() })
    else if (message.kind === 'frame') this.handler(message.frame)
    else if (message.kind === 'report') this.reported(message.report)
    else this.failed(new Error(message.message))
  }
}
