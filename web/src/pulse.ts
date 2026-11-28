// The pulse of the segments ahead after a move of the window of a menu (`lights.ts`): each lights up and fades, one
// after the other from the furthest (`data-turn`). A pulse adds to those still running (`composite: 'add'`): a move
// never cuts an earlier one short.
import { watch, type ShallowRef } from 'vue'

// ms of one pulse, the part of it that rises, the opacity it adds at its peak, and ms between two turns.
const DURATION = 740
const RISE = 0.22
const ADDED = 0.7
const STAGGER = 100

function pulse(element: HTMLElement | SVGElement): void {
  const frames = [{ opacity: 0 }, { opacity: ADDED, offset: RISE }, { opacity: 0 }]
  const delay = Number(element.dataset.turn) * STAGGER
  element.animate(frames, { duration: DURATION, delay, easing: 'ease-out', composite: 'add' })
}

// Pulses the elements with `data-turn` below `root` whenever `moves` (the moves of the window so far) changes.
export function usePulse(root: Readonly<ShallowRef<HTMLElement | SVGElement | null>>, moves: () => number): void {
  watch(moves, () => root.value?.querySelectorAll<HTMLElement | SVGElement>('[data-turn]').forEach(pulse), {
    flush: 'post',
  })
}
