// The worker side of the browser host around the Python bridge: each input gets the time of the runtime (`now`), its
// outputs go to the page, its timers are set here. Once per frame after an input, `tell` lets the host send the pages
// the tables that changed, as TouchDesigner does at the end of a frame.
import type { FromWorker, Input, Output } from '../messages.ts'
import type { Bridge } from './python.ts'

export interface Timing {
  // Seconds since the epoch, the clock MIDI input is stamped with (`clockOf`).
  now(): number
  later(seconds: number, call: () => void): void
  // Calls `call` at the end of the current frame.
  frame(call: () => void): void
}

// A frame of the runtime, ms: the panel gets the tables at most this often.
const FRAME = 1000 / 60

export const browserTiming: Timing = {
  now: () => (performance.timeOrigin + performance.now()) / 1000,
  later: (seconds, call) => setTimeout(call, seconds * 1000),
  frame: (call) => setTimeout(call, FRAME),
}

export class Runtime {
  private readonly bridge: Bridge
  private readonly timing: Timing
  private readonly post: (message: FromWorker) => void
  private telling = false

  constructor(bridge: Bridge, timing: Timing, post: (message: FromWorker) => void) {
    this.bridge = bridge
    this.timing = timing
    this.post = post
  }

  // One input; a failure goes to the page as `error`, and the host takes the next input.
  handle(input: Input): void {
    try {
      const text = this.bridge.handle(JSON.stringify({ ...input, now: this.timing.now() }))
      for (const output of JSON.parse(text) as Output[]) this.route(output)
    } catch (error) {
      this.post({ kind: 'error', message: error instanceof Error ? error.message : String(error) })
    }
    if (input.kind !== 'tell') this.schedule()
  }

  private route(output: Output): void {
    if (output.kind !== 'later') return this.post(output)
    this.timing.later(output.seconds, () => this.handle({ kind: 'fire', id: output.id }))
  }

  private schedule(): void {
    if (this.telling) return
    this.telling = true
    this.timing.frame(() => {
      this.telling = false
      this.handle({ kind: 'tell' })
    })
  }
}
