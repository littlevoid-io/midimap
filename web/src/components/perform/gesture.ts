// The gesture of a control with a position (fader, encoder) in `perform`: a drag from the press point, the wheel and
// a double click that resets it. Each kind sets it up in its component (`FaderDrive`, `EncoderDrive`); the maths are
// in `gestures.ts`. It acts on presses and wheel turns over its hit area (`area.ts`): in `edit`, the shape only.
import {
  dragged,
  isDouble,
  notched,
  rollBase,
  scaleOf,
  wheelStep,
  type Drag,
  type Point,
  type Roll,
} from '../../gestures'
import type { ControlState } from '../../protocol'
import { drive } from '../../state/drive'
import { hostKeys, keysOf } from '../../state/keys'
import { act } from '../../state/panel'
import { follow } from '../../state/pointer'
import type { Area } from './area'

// `horizontal`: a drag right also turns it up. `fine`: the scale of a step while Shift is held. `step`: the wheel step
// of a value without steps. `double`: ms between the two presses of a double click. `hold`: ms a wheel notch counts
// from the position the notch before set (the host has not sent it back yet).
export type Settings = { horizontal: boolean; fine: number; step: number; double: number; hold: number }

export class Gesture {
  private drag: Drag | null = null
  // When the last press started that could be the first of a double click (ms).
  private press = -Infinity
  private roll: Roll | null = null
  // The drag follows the moves the host passes over the socket (`state/pointer.ts`): a mouse drag.
  private following = false
  // A move of the host arrived during this drag: from then on it takes no mouse event. In `edit` the host sends both,
  // its mouse events held at the edge of the panel.
  private hosted = false

  constructor(
    private readonly control: () => ControlState,
    private readonly settings: Settings,
    private readonly area: Area,
  ) {}

  // A press on the hit area starts a drag over `travel` px; the second press of a double click resets the control to
  // its preset value instead (`act` `reset`).
  pressed(event: PointerEvent, travel: number): void {
    if (!this.area.takes(event) || this.drag) return
    const doubled = isDouble(this.press, event.timeStamp, this.settings.double)
    this.press = doubled ? -Infinity : event.timeStamp
    if (doubled) return act('reset', { kind: 'control', name: this.control().control })
    ;(event.currentTarget as HTMLElement).setPointerCapture(event.pointerId)
    this.area.hold(true)
    const point = { x: event.clientX, y: event.clientY }
    const { horizontal } = this.settings
    this.drag = { pointer: event.pointerId, position: this.control().position ?? 0, point, travel, horizontal }
    this.following = event.pointerType === 'mouse'
    this.hosted = false
    if (this.following) follow((moved) => this.hostMoved(moved))
  }

  moved(event: PointerEvent): void {
    this.area.hovered(event)
    if (this.drag?.pointer !== event.pointerId || this.hosted) return
    this.to({ x: event.clientX, y: event.clientY }, scaleOf(keysOf(event).shift, event.pointerType, this.settings.fine))
  }

  released(event: PointerEvent): void {
    if (this.drag?.pointer !== event.pointerId) return
    this.drag = null
    this.area.hold(false)
    if (this.following) follow(null)
  }

  // One wheel notch steps the control, from the position the notch before set while the host has not answered.
  rolled(event: WheelEvent): void {
    if (!this.area.reaches(event)) return
    event.preventDefault()
    const { position, steps, control } = this.control()
    const { step, fine, hold } = this.settings
    const base = rollBase(this.roll, position ?? 0, event.timeStamp, hold)
    const next = notched(base, event.deltaY, wheelStep(steps, step, scaleOf(keysOf(event).shift, 'mouse', fine)))
    this.roll = { position: next, time: event.timeStamp }
    if (next !== base) drive(control, next)
  }

  private hostMoved(point: Point): void {
    this.hosted = true
    this.to(point, scaleOf(hostKeys().shift, 'mouse', this.settings.fine))
  }

  // The drag moves to `point`; a drag that moved is no first press of a double click.
  private to(point: Point, scale: number): void {
    if (!this.drag) return
    const next = dragged(this.drag, point, scale)
    if (next.position !== this.drag.position) {
      drive(this.control().control, next.position)
      this.press = -Infinity
    }
    this.drag = next
  }
}
