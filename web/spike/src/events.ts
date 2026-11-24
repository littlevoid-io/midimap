// Synthetic Launch Control XL 3 input (DAW mode, absolute encoders, `profiles/lcxl3.tsv`): a hand turning the encoders
// and faders one after another, with a button press now and then. Index `i` gives the same message every run.

const ANALOG = 0xbf
const BUTTONS = 0xb0
// Controller numbers: encoders k1-k24, faders s1-s8, buttons b1-b16.
const ENCODERS = 13
const FADERS = 5
const PRESSES = 37
// Messages per control before the hand moves to the next one; every 50th message is a button edge.
const SWEEP = 64
const PRESS_EVERY = 50
// The timer that sends the events: browsers hold a nested timeout to at least 4 ms, so a tick sends what is due.
const TICK = 1

export function message(i: number): number[] {
  if (i % PRESS_EVERY === 0) {
    const press = Math.floor(i / PRESS_EVERY)
    return [BUTTONS, PRESSES + (Math.floor(press / 2) % 16), press % 2 === 0 ? 127 : 0]
  }
  const control = Math.floor(i / SWEEP) % 32
  const step = i % (2 * SWEEP)
  const value = step < SWEEP ? step * 2 : (2 * SWEEP - step) * 2 - 1
  const number = control < 24 ? ENCODERS + control : FADERS + control - 24
  return [ANALOG, number, Math.max(0, Math.min(127, value))]
}

// Sends `total` messages at `rate` per second, by the clock: each timer tick sends what is due, a late tick several.
// `ticks` gets the time between ticks (ms): a stall of the thread, also a JS or wasm GC, shows there.
export class Sender {
  readonly ticks: number[] = []
  private readonly send: (message: number[]) => void
  private readonly total: number
  private readonly rate: number
  private begin = 0
  private last = 0
  private sent = 0
  private done: () => void = () => {}

  constructor(send: (message: number[]) => void, total: number, rate: number) {
    this.send = send
    this.total = total
    this.rate = rate
  }

  run(): Promise<void> {
    this.begin = this.last = performance.now()
    return new Promise((resolve) => {
      this.done = resolve
      this.tick()
    })
  }

  private tick(): void {
    const now = performance.now()
    this.ticks.push(now - this.last)
    this.last = now
    const due = Math.min(this.total, Math.floor(((now - this.begin) * this.rate) / 1000))
    while (this.sent < due) this.send(message(this.sent++))
    if (this.sent < this.total) setTimeout(() => this.tick(), TICK)
    else this.done()
  }
}
