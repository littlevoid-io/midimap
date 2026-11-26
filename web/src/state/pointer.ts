// The cursor of the panel in TouchDesigner while its left button is held in `perform` (`pointer` of the host): the
// host passes these moves to the page as no mouse event, also beyond the panel. The drag that follows the mouse gets
// them, in px of the page.
import { pointOf, type Point } from '../gestures'
import type { Pointer } from '../protocol'
import { frame } from './frame'

let follower: ((point: Point) => void) | null = null

// `next` gets the moves of the host from now on; null: nobody.
export function follow(next: ((point: Point) => void) | null): void {
  follower = next
}

export function pointed(message: Pointer): void {
  follower?.(pointOf(message.u, message.v, frame().element.getBoundingClientRect()))
}
