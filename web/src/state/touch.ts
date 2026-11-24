// The controls without a binding that were moved or pressed, with the count of their touches. An encoder or a fader
// stays touched until the tail of its glow ends, `TAIL` after its last touch; a button while it is held, and `RELEASE`
// after its physical release, so that its light fades out.
import { shallowRef } from 'vue'
import { RELEASE, TAIL } from '../flare'
import type { ControlState } from '../protocol'
import { releasedIn, touchedIn } from '../touch'

export const touches = shallowRef(new Map<string, number>())
const timers = new Map<string, ReturnType<typeof setTimeout>>()

function release(name: string): void {
  timers.delete(name)
  const next = new Map(touches.value)
  next.delete(name)
  touches.value = next
}

// Ends the touch of `name` in `delay` ms; without `delay` it lasts until a later call gives one.
function schedule(name: string, delay?: number): void {
  clearTimeout(timers.get(name))
  timers.delete(name)
  if (delay !== undefined)
    timers.set(
      name,
      setTimeout(() => release(name), delay),
    )
}

// Counts the touches from the controls of one snapshot to those of the next.
export function touch(before: ControlState[], after: ControlState[]): void {
  for (const name of releasedIn(before, after)) if (touches.value.has(name)) schedule(name, RELEASE)
  const names = new Set(touchedIn(before, after))
  if (!names.size) return
  const next = new Map(touches.value)
  for (const control of after.filter((control) => names.has(control.control))) {
    next.set(control.control, (next.get(control.control) ?? 0) + 1)
    schedule(control.control, control.kind === 'button' ? undefined : TAIL)
  }
  touches.value = next
}
