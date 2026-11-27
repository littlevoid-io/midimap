// The size the page painted at (`size.ts`) on stand-ins for the window, the body and its animation frames: a repaint at
// each resize, one report two frames after a burst of resizes, one after a resend, none after stop.
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import { SizeWatch, type Painted } from '../../src/weblink/size'

let listeners: Map<string, () => void>
// The callbacks of the next animation frame.
let frames: Map<number, () => void>
let made = 0
const reports: Painted[] = []
const style = { opacity: '' }

beforeEach(() => {
  listeners = new Map()
  frames = new Map()
  reports.length = 0
  style.opacity = ''
  vi.stubGlobal('addEventListener', (type: string, listener: () => void) => listeners.set(type, listener))
  vi.stubGlobal('removeEventListener', (type: string) => listeners.delete(type))
  vi.stubGlobal('requestAnimationFrame', (callback: () => void) => {
    frames.set(++made, callback)
    return made
  })
  vi.stubGlobal('cancelAnimationFrame', (id: number) => frames.delete(id))
  vi.stubGlobal('innerWidth', 1100)
  vi.stubGlobal('innerHeight', 600)
  vi.stubGlobal('devicePixelRatio', 1.5)
  vi.stubGlobal('document', { body: { style } })
})

afterEach(() => vi.unstubAllGlobals())

// Runs the callbacks of one animation frame.
function frame(): void {
  const due = [...frames.values()]
  frames.clear()
  for (const callback of due) callback()
}

test('a burst of resizes is reported once, two frames after the last, with the device pixel ratio', () => {
  new SizeWatch((size) => reports.push(size))
  listeners.get('resize')?.()
  expect(style.opacity).toBe('0.999')
  frame()
  vi.stubGlobal('innerWidth', 1200)
  listeners.get('resize')?.()
  frame()
  expect(reports).toEqual([])
  frame()
  expect(reports).toEqual([{ width: 1200, height: 600, ratio: 1.5 }])
  expect(style.opacity).toBe('')
})

test('a resend reports the size without a resize or a repaint; a stopped watch reports nothing', () => {
  const watch = new SizeWatch((size) => reports.push(size))
  watch.resend()
  expect(style.opacity).toBe('')
  frame()
  frame()
  expect(reports).toEqual([{ width: 1100, height: 600, ratio: 1.5 }])
  watch.resend()
  watch.stop()
  frame()
  frame()
  expect(listeners.has('resize')).toBe(false)
  expect(reports.length).toBe(1)
})
