// Marks on the elements of a library while they would be dragged, and the ghost of a drag. A mark is an attribute on
// the element, styled by a sheet the document adopts: its only selectors are that attribute, so nothing else on the
// page changes. `grab`: the grab cursor over the whole element (Alt held). `ghost`: the outline of the overlay
// (`overlay.ts`, ink-1 of the panel) on the element for the drag image, which Chrome takes after `dragstart`.
const ATTRIBUTE = 'data-midimap-drag'

const STYLES = `
[${ATTRIBUTE}='grab'], [${ATTRIBUTE}='grab'] * { cursor: grab !important; }
[${ATTRIBUTE}='ghost'] { outline: 2px solid #eef1f6 !important; outline-offset: -2px !important; border-radius: 6px; }
`

export type Mark = 'grab' | 'ghost'

// The mark of one element at a time, while the sheet is adopted (until `destroy`).
export class Marks {
  private readonly sheet = new CSSStyleSheet()
  private marked: HTMLElement | null = null

  constructor() {
    this.sheet.replaceSync(STYLES)
    document.adoptedStyleSheets = [...document.adoptedStyleSheets, this.sheet]
  }

  // Marks `element` in place of the one before; null: none.
  set(element: HTMLElement | null, mark: Mark = 'grab'): void {
    if (this.marked !== element) this.marked?.removeAttribute(ATTRIBUTE)
    this.marked = element
    element?.setAttribute(ATTRIBUTE, mark)
  }

  // The drag of `event` shows `element` under the cursor, outlined, held at the point it was grabbed.
  ghost(event: DragEvent, element: HTMLElement): void {
    const box = element.getBoundingClientRect()
    this.set(element, 'ghost')
    event.dataTransfer?.setDragImage(element, event.clientX - box.left, event.clientY - box.top)
    setTimeout(() => this.unmark(element))
  }

  private unmark(element: HTMLElement): void {
    if (this.marked === element) this.set(null)
  }

  destroy(): void {
    this.set(null)
    document.adoptedStyleSheets = document.adoptedStyleSheets.filter((sheet) => sheet !== this.sheet)
  }
}
