// @vitest-environment happy-dom
// The hover area of a row: the events of a real move from the row to its tab keep the tab; away from it, it hides.
import { expect, test } from 'vitest'
import { Hover } from '../../src/adapters/hover.ts'
import type { Row } from '../../src/adapters/rows.ts'

function boxed(element: HTMLElement, x: number, y: number, width: number, height: number): HTMLElement {
  element.getBoundingClientRect = () => new DOMRect(x, y, width, height)
  return element
}

// happy-dom lays nothing out: a viewport of 1000 by 800.
for (const [name, value] of [
  ['clientWidth', 1000],
  ['clientHeight', 800],
] as const)
  Object.defineProperty(document.documentElement, name, { value, configurable: true })

// A panel at (290, 90) with one row at (300, 100), 240 by 28: its tab lies at x 280 to 298, y 102 to 126.
function scene() {
  const root = boxed(document.body.appendChild(document.createElement('div')), 290, 90, 260, 200)
  const element = boxed(root.appendChild(document.createElement('div')), 300, 100, 240, 28)
  const row: Row = { element, bar: element, targets: ['a:x'], owners: [] }
  const hover = new Hover(root, { row: (at) => (element.contains(at) ? row : null) }, new AbortController().signal)
  return { root, element, hover, tab: hover.overlay.tab }
}

function move(target: EventTarget, x: number, y: number): void {
  target.dispatchEvent(new PointerEvent('pointermove', { bubbles: true, composed: true, clientX: x, clientY: y }))
}

function shown(hover: Hover): boolean {
  return hover.overlay.element.style.display !== 'none' && hover.row !== null
}

test('a move from the row over the panel and the page to its tab keeps the tab, then outlines the row', () => {
  const { root, element, hover, tab } = scene()
  move(element, 420, 114)
  expect(shown(hover)).toBe(true)
  element.dispatchEvent(new PointerEvent('pointerout', { bubbles: true, relatedTarget: root }))
  move(root, 299, 114)
  root.dispatchEvent(new PointerEvent('pointerleave', { relatedTarget: document.body }))
  move(document.body, 292, 114)
  expect(shown(hover)).toBe(true)
  tab.dispatchEvent(new PointerEvent('pointerenter'))
  move(hover.overlay.element, 289, 114)
  expect([shown(hover), hover.overlay.element.hasAttribute('data-active')]).toEqual([true, true])
  hover.destroy()
})

test('away from the row, its outline and its tab, the tab hides', () => {
  const { root, element, hover } = scene()
  move(element, 420, 114)
  move(root, 420, 200)
  expect(shown(hover)).toBe(false)
  move(element, 420, 114)
  move(document.body, 100, 114)
  expect(shown(hover)).toBe(false)
  hover.destroy()
})
