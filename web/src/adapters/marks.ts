// The outline of a row or folder that a drag would carry, and the ghost of a drag. The outline is an attribute on the
// element of the library, styled by a sheet the document adopts: its only selectors are that attribute, so nothing
// else on the page changes. `grab` also shows the grab cursor over the whole element (Alt held).
const ATTRIBUTE = 'data-midimap-drag'

const STYLES = `
[${ATTRIBUTE}] { outline: 1px solid #ffb547 !important; outline-offset: -1px !important; }
[${ATTRIBUTE}='grab'], [${ATTRIBUTE}='grab'] * { cursor: grab !important; }
`

export type Mark = 'line' | 'grab'

// The outline of one element at a time, while the sheet is adopted (until `destroy`).
export class Marks {
  private readonly sheet = new CSSStyleSheet()
  private marked: HTMLElement | null = null

  constructor() {
    this.sheet.replaceSync(STYLES)
    document.adoptedStyleSheets = [...document.adoptedStyleSheets, this.sheet]
  }

  // Outlines `element` in place of the one before; null: none.
  set(element: HTMLElement | null, mark: Mark = 'line'): void {
    if (this.marked !== element) this.marked?.removeAttribute(ATTRIBUTE)
    this.marked = element
    element?.setAttribute(ATTRIBUTE, mark)
  }

  destroy(): void {
    this.set(null)
    document.adoptedStyleSheets = document.adoptedStyleSheets.filter((sheet) => sheet !== this.sheet)
  }
}

// The drag of `event` shows `element` under the cursor, held at the point it was grabbed.
export function ghost(event: DragEvent, element: HTMLElement): void {
  const box = element.getBoundingClientRect()
  event.dataTransfer?.setDragImage(element, event.clientX - box.left, event.clientY - box.top)
}
