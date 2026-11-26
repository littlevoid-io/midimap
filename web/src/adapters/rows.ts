// The rows of a panel library as the mapper uses them. A row of a param or the header of a folder drags its targets
// onto the panel of the mapper (an HTML drag, `../host/drags.ts`) in two ways: from the handle shown at its left edge
// (`hover.ts`), or with Alt held, from anywhere on it. The library never sees those presses, their clicks or mouse
// downs, so a slider does not move and a folder does not toggle; every other press stays the library's. A press or a
// focus in a folder makes it the active owner.
import type { Param } from '../host/adapter.ts'
import { ownerOfTarget } from '../host/adapter.ts'
import { endDrag, startDrag } from '../host/drags.ts'
import { Hover } from './hover.ts'
import { ghost } from './marks.ts'

export interface Row {
  // Outlined and shown under the cursor in a drag: the row of a param, a folder with its body.
  element: HTMLElement
  // Where the handle sits: the row itself, the header of a folder.
  bar: HTMLElement
  targets: string[]
}

export interface Rows {
  // The row of a param or the folder of a header at `element`; null elsewhere, and for a folder without params.
  row(element: Element): Row | null
  // The owner of the folder at `element`; null outside the panel.
  owner(element: Element): string | null
}

// What a drag of the folder `owner` carries: the targets Follow maps for it, its own params in panel order (not
// those of the folders inside it).
export function folderTargets(params: Param[], owner: string): string[] {
  return params.map((param) => param.id).filter((target) => ownerOfTarget(target) === owner)
}

export class RowListener {
  private readonly rows: Rows
  private readonly activate: (owner: string) => void
  private readonly controller = new AbortController()
  private readonly hover: Hover
  // The row pressed with Alt, draggable until its drag ends or the press does.
  private held: Row | null = null

  constructor(root: HTMLElement, rows: Rows, activate: (owner: string) => void) {
    this.rows = rows
    this.activate = activate
    const { signal } = this.controller
    this.hover = new Hover(root, rows, signal)
    const grip = this.hover.grip.element
    root.addEventListener('pointerdown', (event) => this.press(event), { capture: true, signal })
    root.addEventListener('focusin', (event) => this.follow(event.target), { capture: true, signal })
    for (const kind of ['mousedown', 'click'])
      root.addEventListener(kind, (event) => this.block(event as MouseEvent), { capture: true, signal })
    root.addEventListener('pointerup', () => this.release(), { capture: true, signal })
    root.addEventListener('dragstart', (event) => this.start(event), { signal })
    grip.addEventListener('pointerdown', () => this.follow(this.hover.row?.bar ?? null), { signal })
    grip.addEventListener('dragstart', (event) => this.grab(event), { signal })
    for (const element of [root, grip]) element.addEventListener('dragend', () => this.end(), { signal })
  }

  destroy(): void {
    this.end()
    this.controller.abort()
    this.hover.destroy()
  }

  private follow(element: EventTarget | null): void {
    const owner = element instanceof Element ? this.rows.owner(element) : null
    if (owner !== null) this.activate(owner)
  }

  private press(event: PointerEvent): void {
    this.follow(event.target)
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

  // A drag of the row pressed with Alt.
  private start(event: DragEvent): void {
    if (this.held && event.target === this.held.element) this.carry(event, this.held)
  }

  // A drag from the handle.
  private grab(event: DragEvent): void {
    const row = this.hover.row
    if (row) this.carry(event, row)
    else event.preventDefault()
  }

  private carry(event: DragEvent, row: Row): void {
    startDrag(event, row.targets)
    this.hover.carry(row)
    ghost(event, row.element)
  }

  private release(): void {
    if (this.held) this.held.element.draggable = false
    this.held = null
    endDrag()
  }

  private end(): void {
    this.release()
    this.hover.end()
  }
}
