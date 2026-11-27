// What a drag would carry, drawn over the panel of a library in the look of the mapper (`frame.ts`): the tab of the
// drag handle at rest, glass with a hairline edge; the outline with its tab, `active`, while the cursor is on the tab,
// with Alt held, and in the drag. One element in the `<body>`, never inside the rows of the library (which re-renders
// them and, in DialKit, finds its controls by child index), and no pointer events but on the tab. Its looks live in
// its shadow root, the tokens of the panel (`../styles.css`) with them: the styles of the page do not reach them. No
// `all: initial` on the tab: that also resets `-webkit-user-drag`, and Chrome then starts no drag from it.
import type { Rect } from '../geometry'
import { frame, type Frame } from './frame.ts'

const STYLES = `
:host {
  --color-ink-1: #eef1f6; --color-ink-2: #b3b9c6; --color-hair-2: rgb(255 255 255 / 0.11);
  --color-glass: rgb(26 31 42 / 0.74); --blur-glass: 14px;
  position: fixed; inset: 0; z-index: 2147483647; pointer-events: none; overflow: hidden;
}
.glass { position: absolute; background: var(--color-glass); backdrop-filter: blur(var(--blur-glass)); }
svg { position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; }
path { fill: none; }
.edge { stroke: var(--color-hair-2); stroke-width: 1; }
.outline { stroke: var(--color-ink-1); stroke-width: 2; }
.tab {
  position: absolute; display: flex; align-items: center; justify-content: center; box-sizing: border-box;
  pointer-events: auto; cursor: grab; color: var(--color-ink-2);
}
:host([data-active]) .tab, .tab:hover { color: var(--color-ink-1); }
.tab svg { position: static; width: 14px; height: 14px; fill: currentColor; pointer-events: none; }
`

// drag_indicator of Material Symbols (Rounded), the icons of the panel: its font is not there in a shadow root.
const GRIP = [9, 15].flatMap((x) => [6, 12, 18].map((y) => `<circle cx="${x}" cy="${y}" r="2" />`)).join('')

const MARKUP = `<style>${STYLES}</style><div class="glass"></div>
<svg aria-hidden="true"><path class="edge" /><path class="outline" /></svg>
<div class="tab" draggable="true" title="Drag onto the midimap panel"><svg viewBox="0 0 24 24">${GRIP}</svg></div>`

// The element and its bar the overlay is drawn for.
export interface Framed {
  element: HTMLElement
  bar: HTMLElement
}

export class Overlay {
  readonly element = document.createElement('midimap-drag')
  readonly tab: HTMLElement
  private readonly shadow: ShadowRoot
  private shown: Framed | null = null
  // The frame drawn; null while hidden.
  private drawn: Frame | null = null

  constructor() {
    this.shadow = this.element.attachShadow({ mode: 'open' })
    this.shadow.innerHTML = MARKUP
    this.tab = this.shadow.querySelector('.tab') as HTMLElement
    this.element.style.display = 'none'
    document.body.append(this.element)
  }

  // Draws the tab of `framed`, with its outline when `active`; null: nothing.
  show(framed: Framed | null, active: boolean): void {
    this.shown = framed
    this.element.toggleAttribute('data-active', active)
    this.place()
  }

  // Follows the element after a scroll or a change of the layout.
  place(): void {
    const found = this.shown?.element.isConnected ? frameOf(this.shown) : null
    this.drawn = found
    this.element.style.display = found ? '' : 'none'
    if (found) this.draw(found)
  }

  // True where the point (x, y) of the viewport is on the outline drawn or its tab, the gap between them included.
  covers(x: number, y: number): boolean {
    const found = this.drawn
    return found !== null && (inside(found.box, x, y) || inside(found.tab, x, y))
  }

  destroy(): void {
    this.element.remove()
  }

  private draw(found: Frame): void {
    const [edge, outline] = this.shadow.querySelectorAll('path')
    const active = this.element.hasAttribute('data-active')
    edge.setAttribute('d', active ? '' : found.edge)
    outline.setAttribute('d', active ? found.outline : '')
    Object.assign(this.tab.style, pixels(found.tab))
    const glass = this.shadow.querySelector('.glass') as HTMLElement
    Object.assign(glass.style, { ...pixels(found.glass), clipPath: `path(evenodd, '${found.clip}')` })
  }
}

function inside(rect: Rect, x: number, y: number): boolean {
  return x >= rect.x && x <= rect.x + rect.width && y >= rect.y && y <= rect.y + rect.height
}

function pixels(rect: Rect): Partial<CSSStyleDeclaration> {
  return { left: `${rect.x}px`, top: `${rect.y}px`, width: `${rect.width}px`, height: `${rect.height}px` }
}

// The overflow of an element that clips what lies inside it.
const CLIPS = /hidden|auto|scroll|clip/

// Where `element` shows: the viewport, cut by every ancestor that clips its overflow.
function clipOf(element: HTMLElement): DOMRect {
  let clip = viewport()
  for (let parent = element.parentElement; parent; parent = parent.parentElement) {
    const { overflowX, overflowY } = getComputedStyle(parent)
    if (!CLIPS.test(`${overflowX} ${overflowY}`)) continue
    const box = parent.getBoundingClientRect()
    const [x, y] = [Math.max(clip.x, box.x), Math.max(clip.y, box.y)]
    clip = new DOMRect(x, y, Math.min(clip.right, box.right) - x, Math.min(clip.bottom, box.bottom) - y)
  }
  return clip
}

// The viewport without its scroll bars.
function viewport(): DOMRect {
  return new DOMRect(0, 0, document.documentElement.clientWidth, document.documentElement.clientHeight)
}

function frameOf({ element, bar }: Framed): Frame | null {
  return frame(element.getBoundingClientRect(), bar.getBoundingClientRect(), clipOf(element), viewport())
}
