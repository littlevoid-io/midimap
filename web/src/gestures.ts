// The maths of the gestures that drive a control in `perform` (`components/perform`): a drag moves a position 0..1
// relative to where it was at the press, so a tap moves nothing; a wheel notch steps it; two quick presses reset it.

// A point of the page, px from its top left.
export type Point = { x: number; y: number }
// `pointer`: the pointer that drags; `position`: where the drag has moved the control; `point`: the pointer at the
// last move; `travel`: the drag over the full range, px; `horizontal`: a drag right also moves it up.
export type Drag = { pointer: number; position: number; point: Point; travel: number; horizontal: boolean }
// The position the last wheel notch set, and when (ms).
export type Roll = { position: number; time: number }

export function clamp(position: number): number {
  return Math.min(Math.max(position, 0), 1)
}

// The drag after the pointer moved to `point`: up is more, and right too when `horizontal`. `scale` shortens the step
// (fine adjustment). Each move adds to the position before, so a change of `scale` during a drag does not jump.
export function dragged(drag: Drag, point: Point, scale: number): Drag {
  const rise = drag.point.y - point.y + (drag.horizontal ? point.x - drag.point.x : 0)
  return { ...drag, position: clamp(drag.position + (rise / drag.travel) * scale), point }
}

// The scale of a move: `fine` while Shift is held, except on touch, which has no fine mode.
export function scaleOf(shift: boolean, pointerType: string, fine: number): number {
  return shift && pointerType !== 'touch' ? fine : 1
}

// The position step of one wheel notch: one step of a value with `steps` (an int or a menu), else `step` x `scale`.
export function wheelStep(steps: number, step: number, scale: number): number {
  return steps > 1 ? 1 / (steps - 1) : step * scale
}

// The position after one wheel notch of `deltaY` (the wheel turned up: negative, more).
export function notched(position: number, deltaY: number, step: number): number {
  return clamp(position - Math.sign(deltaY) * step)
}

// The position a notch steps from: the one the last notch set while it is younger than `hold` ms (the host has not
// sent it back yet), else `position`, the host's.
export function rollBase(roll: Roll | null, position: number, now: number, hold: number): number {
  return roll && now - roll.time < hold ? roll.position : position
}

// Whether a press at `now` (ms) is the second of a double click: within `limit` ms of the press `before`.
export function isDouble(before: number, now: number, limit: number): boolean {
  return now - before <= limit
}

// Whether `point` is within `pad` px of `box`, the rectangle of a shape: the hit area of a drive in `edit`.
export function isNear(box: Pick<DOMRect, 'left' | 'top' | 'right' | 'bottom'>, point: Point, pad: number): boolean {
  const { left, top, right, bottom } = box
  return point.x >= left - pad && point.x <= right + pad && point.y >= top - pad && point.y <= bottom + pad
}

// The point of the page at (u, v) of the host in `box`, the panel, from its bottom left; beyond 0..1 outside it.
export function pointOf(u: number, v: number, box: Pick<DOMRect, 'left' | 'top' | 'width' | 'height'>): Point {
  return { x: box.left + u * box.width, y: box.top + (1 - v) * box.height }
}
