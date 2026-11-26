// The drag handle the adapters show at the left edge of the row or folder header under the cursor: one element in the
// `<body>`, placed over that bar, never inside the rows of the library (which re-renders them and, in DialKit, finds
// its controls by child index). Its looks live in its shadow root: the styles of the page do not reach them. No
// `all: initial` on it: that also resets `-webkit-user-drag`, and Chrome then starts no drag from it.
const HEIGHT = 22

const STYLES = `
:host {
  position: fixed; z-index: 2147483647; display: flex; align-items: center; justify-content: center;
  width: 14px; border-radius: 3px; cursor: grab; background: rgb(6 8 13 / 0.78); color: #b3b9c6;
}
:host(:hover) { color: #ffb547; }
svg { display: block; width: 6px; height: 10px; fill: currentColor; pointer-events: none; }
`

const DOTS = [1, 5].flatMap((x) => [1, 5, 9].map((y) => `<circle cx="${x}" cy="${y}" r="1" />`)).join('')

export class Grip {
  readonly element = document.createElement('midimap-grip')
  private bar: HTMLElement | null = null

  constructor() {
    const shadow = this.element.attachShadow({ mode: 'open' })
    shadow.innerHTML = `<style>${STYLES}</style><svg viewBox="0 0 6 10" aria-hidden="true">${DOTS}</svg>`
    this.element.draggable = true
    this.element.title = 'Drag onto the mapper panel'
    this.element.style.display = 'none'
    document.body.append(this.element)
  }

  // Shows the handle at the left edge of `bar`; null: hides it.
  show(bar: HTMLElement | null): void {
    this.bar = bar
    this.place()
  }

  // Follows the bar after a scroll or a change of the layout.
  place(): void {
    const { style } = this.element
    if (!this.bar?.isConnected) {
      style.display = 'none'
      return
    }
    const box = this.bar.getBoundingClientRect()
    const height = Math.min(box.height, HEIGHT)
    Object.assign(style, { display: '', left: `${box.left + 2}px`, height: `${height}px` })
    style.top = `${box.top + (box.height - height) / 2}px`
  }

  destroy(): void {
    this.element.remove()
  }
}
