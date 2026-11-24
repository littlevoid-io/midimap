// The mapper in the thread that runs it (page or worker): input, flushes and the benchmark, which times each call.
import { Sender } from './events.ts'
import type { Frame, Report } from './messages.ts'
import type { Mapper } from './runtime.ts'
import { resolution, summary } from './stats.ts'

interface Samples {
  receive: number[]
  flush: number[]
}

export class Thread {
  private readonly mapper: Mapper
  private samples: Samples | null = null
  // The first flush sends every state.
  private dirty = true

  constructor(mapper: Mapper) {
    this.mapper = mapper
  }

  receive(message: number[]): void {
    const begin = performance.now()
    this.mapper.receive(message)
    this.samples?.receive.push(performance.now() - begin)
    this.dirty = true
  }

  // States and feedback, when input came since the last flush.
  flush(): Frame {
    if (!this.dirty) return { feedback: [], changes: {} }
    this.dirty = false
    const begin = performance.now()
    const frame = this.mapper.flush()
    this.samples?.flush.push(performance.now() - begin)
    return frame
  }

  // The next flush sends every state again (a device was connected).
  forget(): void {
    this.mapper.forget()
    this.dirty = true
  }

  // Sends `rate` synthetic events per second for `seconds`; flushes come from the page as in normal use.
  async bench(seconds: number, rate: number): Promise<Report> {
    const samples: Samples = { receive: [], flush: [] }
    const sender = new Sender((message) => this.receive(message), seconds * rate, rate)
    this.mapper.pauses()
    this.samples = samples
    await sender.run()
    this.samples = null
    const timed = { receive: summary(samples.receive), flush: summary(samples.flush), ticks: summary(sender.ticks) }
    const clock = { resolution: resolution(), isolated: crossOriginIsolated }
    return { seconds, rate, ...timed, pauses: this.mapper.pauses(), ...clock }
  }
}
