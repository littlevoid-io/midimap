// The effective CSS cursor under the pointer, reported when it changes. Pointer events only record the point; one
// check runs after them, once the handlers of the page (and the DOM updates they cause, such as a drag class set on
// press) are done. Pointer capture does not change the element under the point: a captured drag reports what is there.

const EVENTS = ['pointermove', 'pointerdown', 'pointerup'] as const
const OPTIONS = { capture: true, passive: true }
// Input types that take text: `auto` shows the text cursor over them.
const TEXT_INPUTS = new Set(['text', 'search', 'email', 'url', 'tel', 'password', 'number'])

// The part of an element that decides whether `auto` is the text cursor.
export interface Editable {
  localName: string
  isContentEditable: boolean
  type?: string
}

export function editable(element: Editable): boolean {
  if (element.isContentEditable || element.localName === 'textarea') return true
  return element.localName === 'input' && TEXT_INPUTS.has(element.type ?? 'text')
}

// The cursor a computed `cursor` value shows: a list (`url(a.png), grab`) by its last keyword; `auto` as the text
// cursor over editable elements, else the arrow.
export function effective(cursor: string, isEditable: boolean): string {
  const name = cursor.split(',').at(-1)?.trim() || 'auto'
  if (name !== 'auto') return name
  return isEditable ? 'text' : 'default'
}

// The cursor at (x, y) of the viewport.
export function cursorAt(x: number, y: number): string {
  const element = document.elementFromPoint(x, y)
  if (!element) return 'default'
  return effective(getComputedStyle(element).cursor, editable(element as HTMLInputElement))
}

export class CursorWatch {
  private point: { x: number; y: number } | null = null
  private last = 'default'
  private timer: ReturnType<typeof setTimeout> | undefined

  // `report` gets each new cursor.
  constructor(private readonly report: (name: string) => void) {
    for (const type of EVENTS) addEventListener(type, this.moved, OPTIONS)
  }

  // Reports the cursor at the next check even when it did not change: the host forgot it.
  resend(): void {
    this.last = ''
    this.schedule()
  }

  stop(): void {
    for (const type of EVENTS) removeEventListener(type, this.moved, OPTIONS)
    clearTimeout(this.timer)
  }

  private moved = (event: PointerEvent): void => {
    this.point = { x: event.clientX, y: event.clientY }
    this.schedule()
  }

  private schedule(): void {
    this.timer ??= setTimeout(this.check)
  }

  private check = (): void => {
    this.timer = undefined
    if (!this.point) return
    const name = cursorAt(this.point.x, this.point.y)
    if (name === this.last) return
    this.last = name
    this.report(name)
  }
}
