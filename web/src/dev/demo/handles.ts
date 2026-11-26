// The drags of the demo targets, in the look and with the hover area of the adapters (`adapters/hover.ts`): a row or
// folder title drags from anywhere on it, so the one under the cursor shows its outline and tab at once; the tab drags
// it as well.
import { Hover } from '../../adapters/hover.ts'
import type { Row } from '../../adapters/rows.ts'
import { endDrag, startDrag } from '../../host/drags.ts'

export class Handles {
  // The row each handle drags: a row of the list, a folder title.
  private readonly handles = new Map<Element, Row>()
  private readonly hover: Hover

  constructor(list: HTMLElement) {
    this.hover = new Hover(list, this, new AbortController().signal, true)
    const { tab } = this.hover.overlay
    tab.addEventListener('dragstart', (event) => this.grab(event))
    tab.addEventListener('dragend', () => this.end())
  }

  // `handle` drags `row`: its targets and owners, `row.element` outlined.
  attach(handle: HTMLElement, row: Row): void {
    handle.draggable = true
    this.handles.set(handle, row)
    handle.addEventListener('dragstart', (event) => this.carry(event, row))
    handle.addEventListener('dragend', () => this.end())
  }

  // The row of the handle at `element` or around it (`Rows.row`).
  row(element: Element): Row | null {
    for (let at: Element | null = element; at; at = at.parentElement) {
      const found = this.handles.get(at)
      if (found) return found
    }
    return null
  }

  private grab(event: DragEvent): void {
    if (this.hover.row) this.carry(event, this.hover.row)
    else event.preventDefault()
  }

  private carry(event: DragEvent, row: Row): void {
    startDrag(event, row.targets, row.owners)
    this.hover.carry(row)
    this.hover.marks.ghost(event, row.element)
  }

  private end(): void {
    endDrag()
    this.hover.end()
  }
}
