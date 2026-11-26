// The panel as one component: `mountPanel(element, transport)` renders it into `element`, which it fills, and talks to
// the host only through `transport`. Embedded (the default) it renders in a shadow root of `element`: the styles of
// the page do not reach it and its own stay inside, but for its fonts and registered properties, which go to the
// document. It hears the keys typed while the focus is inside it. With `page` it is the whole page (`panel.html`):
// styles in the document, keys of the window. One panel per page: the state modules are singletons.
import { createApp, type App as VueApp } from 'vue'
import App from './App.vue'
import { adoptStyles, dropStyles, type Adopted } from './sheets'
import { place, vacant } from './state/frame'
import { attach } from './state/host'
import { forget, receive } from './state/messages'
import { closed } from './state/panel'
import type { Transport } from './transport'

export type { ToHost, ToPage } from './protocol'
export type { Transport, TransportEvents } from './transport'

export interface PanelOptions {
  // The panel is the whole page: TouchDesigner finds its cursor with `document.elementFromPoint` and gives it keys on
  // `document.activeElement`, which a shadow root would hide.
  page?: boolean
}

// A mounted panel.
export interface Panel {
  unmount(): void
}

// The outer element: what the panel inherits from nothing of the page (`.panel`, `styles.css`), and its look.
const CLASSES = 'panel h-full overflow-hidden bg-ground font-sans text-xs text-ink-1 select-none'

class Mounted implements Panel {
  private mounted = true

  constructor(
    private readonly app: VueApp,
    private readonly transport: Transport,
    private readonly root: HTMLElement,
    private readonly adopted: Adopted[],
    private readonly release: (() => void) | undefined,
  ) {}

  unmount(): void {
    if (!this.mounted) return
    this.mounted = false
    this.release?.()
    this.transport.disconnect()
    attach(null)
    this.app.unmount()
    this.root.remove()
    dropStyles(this.adopted)
    place(null)
    forget()
  }
}

// The outer element of the panel, with the element the app renders in and the one popovers render in.
function outer(page: boolean): { root: HTMLElement; content: HTMLElement; portal: HTMLElement } {
  const root = document.createElement('div')
  root.className = CLASSES
  // Focusable, so a click in the panel moves the focus (and the keys) to it.
  if (!page) root.tabIndex = -1
  const content = document.createElement('div')
  content.className = 'h-full'
  const portal = document.createElement('div')
  root.append(content, portal)
  return { root, content, portal }
}

export function mountPanel(element: HTMLElement, transport: Transport, options: PanelOptions = {}): Panel {
  vacant()
  const page = options.page ?? false
  const tree = page ? document : (element.shadowRoot ?? element.attachShadow({ mode: 'open' }))
  const { root, content, portal } = outer(page)
  const adopted = adoptStyles(tree)
  ;(page ? element : tree).append(root)
  place({ tree, element: root, portal, keys: page ? window : root })
  const app = createApp(App)
  app.mount(content)
  attach(transport)
  transport.connect({ receive, closed })
  return new Mounted(app, transport, root, adopted, transport.mount?.(element))
}
