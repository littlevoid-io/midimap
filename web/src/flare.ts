// The glow of a light rises when its value changes, then fades back: `--flare` (registered in `lights.css`) runs from
// 1 to 0 on the element. A touch of an encoder or a fader without a binding also runs `--touch`, which holds its
// neutral light and fades it out with the tail of the glow. A button without a binding sets `--touch` by CSS while
// held, and its glow follows it (`.held`, `ControlCell.css`).
import { watch, type Ref, type WatchSource } from 'vue'

// ms of the tail of the glow.
export const TAIL = 1800
// ms a button without a binding stays touched after its release: the fade out of its light, `--press-out` of
// `lights.css`.
export const RELEASE = 240
const KEYFRAMES = [{ '--flare': 1 }, { '--flare': 0 }]
// A quick rise is in the first frame; the tail eases out slowly.
const TIMING = { duration: TAIL, easing: 'cubic-bezier(0.25, 0.5, 0.3, 1)' }
const TOUCH_KEYFRAMES = [{ '--touch': 1 }, { '--touch': 1, offset: 0.35 }, { '--touch': 0 }]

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

// Flares `element` and runs its touch light whenever `count`, the touches of its control, counts one more.
export function useTouch(element: Ref<HTMLElement | null>, count: WatchSource<number | undefined>): void {
  watch(count, (now) => {
    if (now === undefined) return
    element.value?.animate(KEYFRAMES, TIMING)
    element.value?.animate(TOUCH_KEYFRAMES, { duration: TAIL })
  })
}
