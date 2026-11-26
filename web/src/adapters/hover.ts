// The row or folder under the cursor in the panel of a library (`rows.ts`), drawn by the overlay (`overlay.ts`): the
// tab of its drag handle, and its outline while the cursor is on the tab or Alt is held (then with the grab cursor over
// all of it), or always (`outlined`: rows that drag from anywhere). Its hover area is its outline and tab with the gap
// between them: the cursor keeps the row there, also outside the panel, so it reaches the tab. During a drag the
// outline stays on what is carried.
import { Marks } from './marks.ts'
import { Overlay } from './overlay.ts'
import type { Row, Rows } from './rows.ts'

export class Hover {
  readonly overlay = new Overlay()
  readonly marks = new Marks()
  private readonly root: HTMLElement
  private readonly rows: Pick<Rows, 'row'>
  private readonly outlined: boolean
  // The row shown; the element under the cursor and the row at it (null: none there).
  row: Row | null = null
  private target: EventTarget | null = null
  private under: Row | null = null
  private alt = false
  private gripped = false
  private carried: Row | null = null

  constructor(root: HTMLElement, rows: Pick<Rows, 'row'>, signal: AbortSignal, outlined = false) {
    this.root = root
    this.rows = rows
    this.outlined = outlined
    const { tab } = this.overlay
    document.addEventListener('pointermove', (event) => this.move(event), { capture: true, passive: true, signal })
    document.documentElement.addEventListener('pointerleave', () => this.away(), { signal })
    tab.addEventListener('pointerenter', () => this.grab(true), { signal })
    tab.addEventListener('pointerleave', (event) => this.ungrab(event), { signal })
    for (const kind of ['keydown', 'keyup'])
      window.addEventListener(kind, (event) => this.key(event as KeyboardEvent), { signal })
    window.addEventListener('blur', () => this.hold(false), { signal })
    window.addEventListener('scroll', () => this.overlay.place(), { capture: true, passive: true, signal })
  }

  destroy(): void {
    this.overlay.destroy()
    this.marks.destroy()
  }

  // `row` is dragged: its outline stays until `end`.
  carry(row: Row): void {
    this.carried = row
    this.render()
  }

  // The drag ended, the cursor is elsewhere: the next move finds the row under it.
  end(): void {
    this.carried = this.row = this.under = null
    this.target = null
    this.gripped = false
    this.render()
  }

  // While a button is held the row stays: Chrome starts no drag from a tab hidden by the first move of a press.
  private move(event: PointerEvent): void {
    this.alt = event.altKey
    if (event.buttons !== 0) return this.render()
    if (event.target !== this.target) {
      this.target = event.target
      const inside = event.target instanceof Element && this.root.contains(event.target)
      this.under = inside ? this.rows.row(event.target) : null
    }
    const near = event.target === this.overlay.element || this.overlay.covers(event.clientX, event.clientY)
    this.row = this.under ?? (near ? this.row : null)
    this.render()
  }

  // The cursor left the page.
  private away(): void {
    this.row = this.under = null
    this.target = null
    this.render()
  }

  private grab(gripped: boolean): void {
    this.gripped = gripped
    this.render()
  }

  // A press on the tab may leave it before its drag starts (a fast move): Chrome starts no drag from a tab hidden by
  // then, so it stays until the drag ends.
  private ungrab(event: PointerEvent): void {
    if (event.buttons === 0) this.grab(false)
  }

  private key(event: KeyboardEvent): void {
    if (event.key === 'Alt') this.hold(event.type === 'keydown')
  }

  private hold(alt: boolean): void {
    this.alt = alt
    this.render()
  }

  private render(): void {
    if (this.carried) return this.overlay.show(this.carried, true)
    this.marks.set(this.alt ? (this.row?.element ?? null) : null)
    this.overlay.show(this.row, this.outlined || this.alt || this.gripped)
  }
}
