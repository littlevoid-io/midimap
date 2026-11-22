// The controls without a binding that were moved or pressed, with the count of their touches. Each stays touched until
// the tail of its glow ends, `TAIL` after its last touch.
import { shallowRef } from 'vue'
import { TAIL } from '../flare'
import type { ControlState } from '../protocol'
import { touchedIn } from '../touch'

export const touches = shallowRef(new Map<string, number>())
const timers = new Map<string, ReturnType<typeof setTimeout>>()

function release(name: string): void {
  timers.delete(name)
  const next = new Map(touches.value)
  next.delete(name)
  touches.value = next
}

// Counts the touches from the controls of one snapshot to those of the next.
export function touch(before: ControlState[], after: ControlState[]): void {
  const names = touchedIn(before, after)
  if (!names.length) return
  const next = new Map(touches.value)
  for (const name of names) {
    next.set(name, (next.get(name) ?? 0) + 1)
    clearTimeout(timers.get(name))
    timers.set(
      name,
      setTimeout(() => release(name), TAIL),
    )
  }
  touches.value = next
}
