// Where the panel is mounted: one panel per page, as the state modules are singletons.
export interface Frame {
  // The tree of the panel's elements: the document, or the shadow root of an embedded panel.
  tree: Document | ShadowRoot
  // The outer element of the panel: points of the host (u, v) are fractions of its box.
  element: HTMLElement
  // Where popovers and tooltips render: inside the panel's styles, outside its layout.
  portal: HTMLElement
  // Where the panel listens for keys: the window for a panel that is the whole page, else its element.
  keys: EventTarget
}

let current: Frame | null = null

export function frame(): Frame {
  if (!current) throw new Error('The panel is not mounted')
  return current
}

// Fails while a panel is mounted on this page.
export function vacant(): void {
  if (current) throw new Error('A panel is mounted on this page already: one panel per page; unmount it first')
}

// The frame of the panel being mounted; null once it is unmounted.
export function place(next: Frame | null): void {
  current = next
}
