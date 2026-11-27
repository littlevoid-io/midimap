// The cursor under the pointer (`cursor.ts`) on stand-ins for the window and the document: what counts as the cursor
// shown, and that a change is reported once, after the pointer events, also after a resend.
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import { CursorWatch, editable, effective } from '../../src/weblink/cursor'

// The computed cursor of the element at each x.
let cursors: string[] = []
let listeners: Map<string, (event: Partial<PointerEvent>) => void>

beforeEach(() => {
  vi.useFakeTimers()
  listeners = new Map()
  vi.stubGlobal('addEventListener', (type: string, listener: (event: Partial<PointerEvent>) => void) =>
    listeners.set(type, listener),
  )
  vi.stubGlobal('removeEventListener', (type: string) => listeners.delete(type))
  vi.stubGlobal('document', {
    elementFromPoint: (x: number) => ({
      x,
      localName: 'div',
      isContentEditable: false,
    }),
  })
  vi.stubGlobal('getComputedStyle', (element: { x: number }) => ({
    cursor: cursors[element.x],
  }))
})

afterEach(() => {
  vi.unstubAllGlobals()
  vi.useRealTimers()
})

function move(x: number, type = 'pointermove'): void {
  listeners.get(type)?.({ clientX: x, clientY: 0 })
}

test('a cursor list counts by its last keyword; auto is the text cursor over editable elements only', () => {
  expect(effective('url(hand.png), grab', false)).toBe('grab')
  expect(effective('pointer', true)).toBe('pointer')
  expect(effective('auto', true)).toBe('text')
  expect(effective('auto', false)).toBe('default')
  expect(effective('', false)).toBe('default')
})

test('text inputs, text areas and editable content are editable; buttons and checkboxes are not', () => {
  expect(editable({ localName: 'input', isContentEditable: false, type: 'search' })).toBe(true)
  expect(editable({ localName: 'textarea', isContentEditable: false })).toBe(true)
  expect(editable({ localName: 'span', isContentEditable: true })).toBe(true)
  expect(
    editable({
      localName: 'input',
      isContentEditable: false,
      type: 'checkbox',
    }),
  ).toBe(false)
  expect(editable({ localName: 'button', isContentEditable: false })).toBe(false)
})

test('a change is reported once, after the events of a frame', () => {
  cursors = ['default', 'pointer', 'pointer', 'grabbing']
  const reported: string[] = []
  new CursorWatch((name) => reported.push(name))
  move(0)
  move(1)
  expect(reported).toEqual([])
  vi.runAllTimers()
  move(2)
  vi.runAllTimers()
  move(3, 'pointerdown')
  vi.runAllTimers()
  expect(reported).toEqual(['pointer', 'grabbing'])
})

test('a resend reports the cursor again at the next check; before a first point it reports nothing', () => {
  cursors = ['crosshair']
  const reported: string[] = []
  const watch = new CursorWatch((name) => reported.push(name))
  watch.resend()
  vi.runAllTimers()
  move(0)
  vi.runAllTimers()
  watch.resend()
  vi.runAllTimers()
  watch.stop()
  move(0)
  vi.runAllTimers()
  expect(reported).toEqual(['crosshair', 'crosshair'])
})
