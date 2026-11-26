// The row or folder under the cursor in the panel of a library (`rows.ts`): the drag handle at its left edge, and its
// outline while the cursor is on the handle or Alt is held (then with the grab cursor over all of it). During a drag
// the outline stays on what is carried.
import { Grip } from './grip.ts'
import { Marks } from './marks.ts'
import type { Row, Rows } from './rows.ts'

export class Hover {
  readonly grip = new Grip()
  private readonly marks = new Marks()
  private readonly root: HTMLElement
  private readonly rows: Rows
  // The row under the cursor and the element it was found at.
  row: Row | null = null
  private target: EventTarget | null = null
  private alt = false
  private gripped = false
  private carried: Row | null = null

  constructor(root: HTMLElement, rows: Rows, signal: AbortSignal) {
    this.root = root
    this.rows = rows
    const grip = this.grip.element
    root.addEventListener('pointermove', (event) => this.move(event), { capture: true, signal })
    root.addEventListener('pointerleave', (event) => this.leave(event), { signal })
    grip.addEventListener('pointerenter', () => this.grab(), { signal })
    grip.addEventListener('pointerleave', (event) => this.ungrab(event), { signal })
    for (const kind of ['keydown', 'keyup'])
      window.addEventListener(kind, (event) => this.key(event as KeyboardEvent), { signal })
    window.addEventListener('blur', () => this.hold(false), { signal })
    window.addEventListener('scroll', () => this.grip.place(), { capture: true, passive: true, signal })
  }

  destroy(): void {
    this.grip.destroy()
    this.marks.destroy()
  }

  // `row` is dragged: its outline stays until `end`.
  carry(row: Row): void {
    this.carried = row
    this.render()
  }

  // The drag ended, the cursor is elsewhere: the next move finds the row under it.
  end(): void {
    this.carried = this.row = null
    this.target = null
    this.gripped = false
    this.render()
  }

  private move(event: PointerEvent): void {
    this.alt = event.altKey
    if (event.target !== this.target) {
      this.target = event.target
      this.row = event.target instanceof Element ? this.rows.row(event.target) : null
    }
    this.render()
  }

  // The cursor left the panel or the handle; it may have gone from one to the other.
  private leave(event: PointerEvent): void {
    const into = event.relatedTarget
    const within = into instanceof Node && (into === this.grip.element || this.root.contains(into))
    if (!within) this.row = this.target = null
    this.render()
  }

  private grab(): void {
    this.gripped = true
    this.render()
  }

  // A press on the handle may leave it before its drag starts (a fast move): Chrome starts no drag from a handle
  // hidden by then, so it stays until the drag ends.
  private ungrab(event: PointerEvent): void {
    if (event.buttons !== 0) return
    this.gripped = false
    this.leave(event)
  }

  private key(event: KeyboardEvent): void {
    if (event.key === 'Alt') this.hold(event.type === 'keydown')
  }

  private hold(alt: boolean): void {
    this.alt = alt
    this.render()
  }

  private render(): void {
    if (this.carried) return this.marks.set(this.carried.element)
    const shown = this.alt || this.gripped ? this.row : null
    this.marks.set(shown?.element ?? null, this.alt ? 'grab' : 'line')
    this.grip.show(this.row?.bar ?? null)
  }
}
