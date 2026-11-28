// The pulse of the segments ahead after a move of the window of a menu (`lights.ts`): each lights up in the color of the control and fades, one
// after the other from the furthest (`data-turn`). A pulse adds to those still running (`composite: 'add'`): a move
// never cuts an earlier one short.
import { watch, type ShallowRef } from 'vue'

// ms of one pulse, the part of it that rises, and ms between two turns.
const DURATION = 450
const RISE = 0.36
const STAGGER = 50
// What a pulse adds at its peak: full opacity and the lit color, on the stroke of an arc or the fill of a bar.
const REST = { opacity: 0, stroke: 'rgb(0 0 0 / 0)', backgroundColor: 'rgb(0 0 0 / 0)' }
const PEAK = { opacity: 1, stroke: 'var(--lit)', backgroundColor: 'var(--lit)', offset: RISE }

function pulse(element: HTMLElement | SVGElement): void {
  const delay = Number(element.dataset.turn) * STAGGER
  element.animate([REST, PEAK, REST], { duration: DURATION, delay, easing: 'ease-out', composite: 'add' })
}

// Pulses the elements with `data-turn` below `root` whenever `moves` (the moves of the window so far) changes.
export function usePulse(root: Readonly<ShallowRef<HTMLElement | SVGElement | null>>, moves: () => number): void {
  watch(moves, () => root.value?.querySelectorAll<HTMLElement | SVGElement>('[data-turn]').forEach(pulse), {
    flush: 'post',
  })
}
