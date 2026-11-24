import type { Summary } from './messages.ts'

export function summary(durations: number[]): Summary {
  const sorted = Float64Array.from(durations).sort()
  return {
    count: sorted.length,
    median: percentile(sorted, 0.5),
    p99: percentile(sorted, 0.99),
    max: sorted.at(-1) ?? 0,
    over1ms: sorted.filter((duration) => duration > 1).length,
  }
}

function percentile(sorted: Float64Array, fraction: number): number {
  return sorted[Math.min(sorted.length - 1, Math.floor(fraction * sorted.length))] ?? 0
}

// The smallest nonzero step of `performance.now()` in a short busy loop.
export function resolution(): number {
  let smallest = Infinity
  let last = performance.now()
  for (let i = 0; i < 20000; i++) {
    const now = performance.now()
    if (now > last) smallest = Math.min(smallest, now - last)
    last = now
  }
  return smallest
}
