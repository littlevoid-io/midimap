// What the page and the thread of the mapper (the page itself or a worker) pass each other.

// Start times in ms: Pyodide loaded, `mapper.zip` unpacked, host imported and built, the sum.
export interface Steps {
  runtime: number
  sources: number
  host: number
  total: number
}

// One flush: the feedback bytes for the device and the targets written since the last flush.
export interface Frame {
  feedback: number[]
  changes: Record<string, number>
}

// Durations in ms.
export interface Summary {
  count: number
  median: number
  p99: number
  max: number
  over1ms: number
}

export interface Report {
  seconds: number
  rate: number
  receive: Summary
  flush: Summary
  // Time between the timer ticks that send the events: a stall of the thread (also a JS or wasm GC) shows here.
  ticks: Summary
  // Python GC pauses (ms), from `gc.callbacks`.
  pauses: number[]
  // The smallest step of `performance.now()` seen (ms); `crossOriginIsolated` of the thread.
  resolution: number
  isolated: boolean
}

export type ToThread =
  | { kind: 'start'; base: string }
  | { kind: 'receive'; message: number[] }
  | { kind: 'flush' }
  | { kind: 'forget' }
  | { kind: 'bench'; seconds: number; rate: number }

export type FromThread =
  | { kind: 'ready'; steps: Steps; start: number[] }
  | { kind: 'frame'; frame: Frame }
  | { kind: 'report'; report: Report }
  | { kind: 'error'; message: string }
