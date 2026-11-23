// The control inputs of the page in `perform`: one `drive` message each. The gestures that make them live in
// `components/perform`. A move is sent with the next frame, the last value of its control winning: one message per
// frame per pointer, as each pointer drives one control. A press or release is sent at once.
import { send } from './host'

const queued = new Map<string, number>()
let frame = 0

function flush(): void {
  frame = 0
  for (const [control, value] of queued) send({ type: 'drive', control, value })
  queued.clear()
}

// Moves `control` to `value`, a position 0..1.
export function drive(control: string, value: number): void {
  queued.set(control, value)
  frame ||= requestAnimationFrame(flush)
}

// Presses (1) or releases (0) `control` now; a move of it still queued is dropped.
export function driveAtOnce(control: string, value: number): void {
  queued.delete(control)
  send({ type: 'drive', control, value })
}
