// The rows of a panel library as the mapper uses them. A press with Alt held on the row of a param starts an HTML drag
// of its targets (`../host/drags.ts`), which the panel of the mapper takes on drop; the library never sees that press,
// its click or its mouse down, so a slider does not move and a folder does not toggle. Without Alt the library keeps
// every press. A press or a focus in a folder makes it the active owner.
import { endDrag, startDrag } from '../host/drags.ts'

export interface Row {
  element: HTMLElement
  targets: string[]
}

export interface Rows {
  // The row of a param at `element`; null outside one.
  row(element: Element): Row | null
  // The owner of the folder at `element`; null outside the panel.
  owner(element: Element): string | null
}

export class RowListener {
  private readonly rows: Rows
  private readonly activate: (owner: string) => void
  private readonly controller = new AbortController()
  // The row pressed with Alt, draggable until its drag ends or the press does.
  private held: Row | null = null

  constructor(root: HTMLElement, rows: Rows, activate: (owner: string) => void) {
    this.rows = rows
    this.activate = activate
    const capture = { capture: true, signal: this.controller.signal }
    root.addEventListener('pointerdown', (event) => this.press(event), capture)
    root.addEventListener('focusin', (event) => this.follow(event), capture)
    for (const kind of ['mousedown', 'click'])
      root.addEventListener(kind, (event) => this.block(event as MouseEvent), capture)
    root.addEventListener('pointerup', () => this.release(), capture)
    root.addEventListener('dragstart', (event) => this.start(event), { signal: this.controller.signal })
    root.addEventListener('dragend', () => this.release(), { signal: this.controller.signal })
  }

  destroy(): void {
    this.release()
    this.controller.abort()
  }

  private follow(event: Event): void {
    const owner = event.target instanceof Element ? this.rows.owner(event.target) : null
    if (owner !== null) this.activate(owner)
  }

  private press(event: PointerEvent): void {
    this.follow(event)
    this.release()
    const row = event.altKey && event.target instanceof Element ? this.rows.row(event.target) : null
    if (!row) return
    event.stopPropagation()
    this.held = row
    row.element.draggable = true
  }

  private block(event: MouseEvent): void {
    if (!event.altKey || !(event.target instanceof Element) || !this.rows.row(event.target)) return
    event.stopPropagation()
    if (event.type === 'click') event.preventDefault()
  }

  private start(event: DragEvent): void {
    if (this.held && event.target === this.held.element) startDrag(event, this.held.targets)
  }

  private release(): void {
    if (this.held) this.held.element.draggable = false
    this.held = null
    endDrag()
  }
}
