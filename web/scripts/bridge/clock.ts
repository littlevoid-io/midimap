// The timing of the worker runtime for the bridge test, as `core/clock.py` keeps time for the traces: advanced by hand,
// the same on every run. Frames run when the test says so (`frames`).
import type { Timing } from '../../src/host/worker/runtime.ts'

export class Clock implements Timing {
  time = 0
  private timers: [number, () => void][] = []
  private pending: (() => void)[] = []

  now(): number {
    return this.time
  }

  later(seconds: number, call: () => void): void {
    this.timers.push([this.time + seconds, call])
  }

  frame(call: () => void): void {
    this.pending.push(call)
  }

  // Moves the time on and makes the calls of `later` that are due, in the order they were asked for.
  advance(seconds: number): void {
    this.time += seconds
    for (let due = this.due(); due; due = this.due()) {
      this.timers.splice(this.timers.indexOf(due), 1)
      due[1]()
    }
  }

  // Ends the frame: the calls of `frame` so far.
  frames(): void {
    for (const call of this.pending.splice(0)) call()
  }

  private due(): [number, () => void] | undefined {
    return this.timers.find(([time]) => time <= this.time)
  }
}
