// The rows of a panel library as the mapper uses them. A row of a param or the header of a folder drags what it
// carries onto the panel of the mapper (an HTML drag, `../host/drags.ts`) in two ways: from the tab of its handle
// (`hover.ts`), or with Alt held, from anywhere on it. The library never sees those presses, their clicks or mouse
// downs, so a slider does not move and a folder does not toggle; every other press stays the library's. A press or a
// focus in a folder makes it the active owner; a press on a pulse or an action holds it (`presses.ts`).
import type { Action, Param } from '../host/adapter.ts'
import { ownerOfTarget } from '../host/adapter.ts'
import { endDrag, startDrag, type Dragged } from '../host/drags.ts'
import { Hover } from './hover.ts'
import { holdPresses } from './presses.ts'
import type { Tracker } from './tracker.ts'

// A param row carries its target; a folder its owner and those of the folders inside it.
export interface Row extends Dragged {
  // Outlined and shown under the cursor in a drag: the row of a param, a folder with its body.
  element: HTMLElement
  // Where the tab sits: the row itself, the header of a folder.
  bar: HTMLElement
}

export interface Rows {
  params(): Param[]
  actions?(): Action[]
  // The row of a param or the folder of a header at `element`; null elsewhere, and for a folder without params.
  row(element: Element): Row | null
  // The owner of the folder at `element`; null outside the panel.
  owner(element: Element): string | null
}

// The owners a drag of the folder `owner` carries: it and the folders inside it that have params, in panel order. Each
// maps as a group of its own (`Groups.add` of the core), as operators dropped in TouchDesigner.
export function folderOwners(params: Param[], owner: string): string[] {
  const owners = params.map((param) => ownerOfTarget(param.id))
  return [...new Set(owners.filter((found) => found === owner || found.startsWith(`${owner}/`)))]
}

// The row of the folder `owner` at `element`, its header `bar`; null without params in it.
export function folderRow(params: Param[], owner: string, element: HTMLElement, bar: HTMLElement): Row | null {
  const owners = folderOwners(params, owner)
  return owners.length > 0 ? { element, bar, targets: [], owners } : null
}

export class RowListener {
  private readonly rows: Rows
  private readonly tracker: Pick<Tracker, 'activate' | 'hold'>
  private readonly controller = new AbortController()
  private readonly hover: Hover
  // The row pressed with Alt, draggable until its drag ends or the press does.
  private held: Row | null = null

  constructor(root: HTMLElement, rows: Rows, tracker: Pick<Tracker, 'activate' | 'hold'>) {
    this.rows = rows
    this.tracker = tracker
    const { signal } = this.controller
    this.hover = new Hover(root, rows, signal)
    holdPresses(root, rows, tracker, signal)
    const { tab } = this.hover.overlay
    root.addEventListener('pointerdown', (event) => this.press(event), { capture: true, signal })
    root.addEventListener('focusin', (event) => this.follow(event.target), { capture: true, signal })
    for (const kind of ['mousedown', 'click'])
      root.addEventListener(kind, (event) => this.block(event as MouseEvent), { capture: true, signal })
    root.addEventListener('pointerup', () => this.release(), { capture: true, signal })
    root.addEventListener('dragstart', (event) => this.start(event), { signal })
    tab.addEventListener('pointerdown', () => this.follow(this.hover.row?.bar ?? null), { signal })
    tab.addEventListener('dragstart', (event) => this.grab(event), { signal })
    for (const element of [root, tab]) element.addEventListener('dragend', () => this.end(), { signal })
  }

  destroy(): void {
    this.end()
    this.controller.abort()
    this.hover.destroy()
  }

  private follow(element: EventTarget | null): void {
    const owner = element instanceof Element ? this.rows.owner(element) : null
    if (owner !== null) this.tracker.activate(owner)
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

  // A drag from the tab.
  private grab(event: DragEvent): void {
    const row = this.hover.row
    if (row) this.carry(event, row)
    else event.preventDefault()
  }

  private carry(event: DragEvent, row: Row): void {
    startDrag(event, row.targets, row.owners)
    this.hover.carry(row)
    this.hover.marks.ghost(event, row.element)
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
