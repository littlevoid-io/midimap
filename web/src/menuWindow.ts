// The window of a menu with more items than its control has segments (`windowed`), kept per cell: where it starts
// (it follows the item only at its ends) and its last move, which the segments ahead show with a pulse.
import { ref, watch } from 'vue'
import { LIMITS, windowed, type Shift } from './lights'
import type { ControlState } from './protocol'

export function useMenuWindow(control: () => ControlState) {
  const start = ref(0)
  const shift = ref<Shift>()
  // Moves so far: each pulse is a new one.
  let count = 0
  watch(
    () => [control().kind, control().steps, control().index ?? 0] as const,
    ([kind, steps, index]) => {
      const next = windowed(steps, index, LIMITS[kind] ?? 0, start.value).start
      const direction = next > start.value ? 1 : -1
      // A change that leaves the window where it is ends the pulse.
      shift.value = next === start.value ? undefined : { direction, count: ++count }
      start.value = next
    },
    { immediate: true },
  )
  return { start, shift }
}
