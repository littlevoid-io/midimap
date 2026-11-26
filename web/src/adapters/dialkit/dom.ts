// Where a little-dialkit panel draws its controls: not part of the API of little-dialkit 0.2.0 or DialKit 2.2.1, which
// it was tested against; their rows carry no path. The body of a folder holds one element per control of its config,
// in config order: a `.little-row` (a control, a curve slider) or a `.dialkit-folder`; the root body holds the action
// row and the slot before them. A folder builds its body when first opened. The toolbar holds the version button
// (`.little-version-button`); the action row names each button by its tooltip (`title`: its label, then its key).
import type { ControlMeta } from 'dialkit/vanilla'
import { keyOf } from './controls.ts'

const ITEM = '.little-row, .dialkit-folder'
const ROOT = '.dialkit-folder-root'
const BODY = ':scope > .dialkit-folder-content > .dialkit-folder-inner'
const HEADER = ':scope > .dialkit-folder-header > .dialkit-folder-header-top'

// The buttons of the action row by the start of their title, longest first: `Save as new version (Ctrl+Shift+S)`.
const ACTIONS: [string, string][] = [
  ['Save as new version', 'saveAs'],
  ['Save', 'save'],
  ['Reset', 'reset'],
]

// The panel's own control at `element`: the version button, a button of the action row (key `active`, `save`,
// `saveAs`, `reset`, as `versions.ts` names them), or the toolbar or action row around another one (key null); null
// elsewhere.
export function toolAt(element: Element): { key: string | null; element: HTMLElement } | null {
  const version = element.closest<HTMLElement>('.little-version-button')
  if (version) return { key: 'active', element: version }
  const button = element.closest<HTMLElement>('.little-action-row > button')
  const label = button?.title ?? ''
  const key = ACTIONS.find(([start]) => label.startsWith(start))?.[1]
  if (button && key) return { key, element: button }
  const bar = element.closest<HTMLElement>('.little-toolbar, .little-action-row')
  return bar ? { key: null, element: bar } : null
}

// The root element of a panel, from its slot (public).
export function rootOf(slot: HTMLElement): HTMLElement {
  const root = slot.closest<HTMLElement>('.little-dialkit')
  if (!root) throw new Error('The slot of the panel is not in a little-dialkit panel')
  return root
}

function items(body: Element): Element[] {
  return [...body.children].filter((child) => child.matches(ITEM))
}

// The indices of the items from the root folder down to the one at `element`; null outside the panel.
function indicesAt(root: Element, element: Element): number[] | null {
  const indices: number[] = []
  let item = element.closest(ITEM)
  while (item && root.contains(item) && !item.matches(ROOT)) {
    const body = item.parentElement as Element
    indices.unshift(items(body).indexOf(item))
    item = body.closest('.dialkit-folder')
  }
  return item && root.contains(item) ? indices : null
}

// The folder whose title bar holds `element` (the root folder too), and that bar; null elsewhere.
export function headerAt(element: Element): { folder: HTMLElement; bar: HTMLElement } | null {
  const bar = element.closest<HTMLElement>('.dialkit-folder-header-top')
  const folder = bar?.parentElement?.parentElement
  return bar && folder?.matches('.dialkit-folder') ? { folder: folder as HTMLElement, bar } : null
}

// The controls from the root down to the one at `element` (empty: the root folder itself); null outside the panel.
export function controlsAt(root: Element, controls: ControlMeta[], element: Element): ControlMeta[] | null {
  const indices = indicesAt(root, element)
  if (!indices) return null
  const chain: ControlMeta[] = []
  for (const index of indices) {
    const meta = (chain.at(-1)?.children ?? controls)[index]
    if (!meta) return null
    chain.push(meta)
  }
  return chain
}

// Opens the folders of `keys` from the root down, as a click on their headers does, and returns the last one.
export function openFolders(root: Element, controls: ControlMeta[], keys: string[]): HTMLElement {
  let folder = root.querySelector(ROOT) as HTMLElement
  let children = controls
  for (const key of keys) {
    const index = children.findIndex((meta) => meta.type === 'folder' && keyOf(meta) === key)
    const next = items(folder.querySelector(BODY) as Element)[index]
    if (!(next instanceof HTMLElement)) throw new Error(`No folder ${keys.join('/')} in the panel`)
    if (next.dataset.open === 'false') next.querySelector<HTMLElement>(HEADER)?.click()
    folder = next
    children = children[index]?.children ?? []
  }
  return folder
}
