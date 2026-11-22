// The glow of a light rises when its value changes, then fades back: `--flare` (registered in `styles.css`) runs from
// 1 to 0 on the element.
import { watch, type Ref, type WatchSource } from 'vue'

const KEYFRAMES = [{ '--flare': 1 }, { '--flare': 0 }]
// A quick rise is in the first frame; the tail eases out slowly.
const TIMING = { duration: 1800, easing: 'cubic-bezier(0.25, 0.5, 0.3, 1)' }

// Flares `element` when `value` changes while `binding` stays the same (a new binding or page is no change).
export function useFlare(
  element: Ref<HTMLElement | null>,
  binding: WatchSource<unknown>,
  value: WatchSource<unknown>,
): void {
  watch([binding, value], ([target, now], [before, then]) => {
    if (target && target === before && now !== then) element.value?.animate(KEYFRAMES, TIMING)
  })
}
