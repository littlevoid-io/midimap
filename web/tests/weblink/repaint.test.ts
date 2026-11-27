// One repaint of the page (`repaint.ts`) on stand-ins for the body and its animation frames: the opacity dips for two
// frames and comes back as it was; a request while one runs changes nothing.
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import { repaint } from '../../src/weblink/repaint'

const style = { opacity: '' }
let frames: (() => void)[] = []

beforeEach(() => {
  style.opacity = ''
  frames = []
  vi.stubGlobal('document', { body: { style } })
  vi.stubGlobal('requestAnimationFrame', (callback: () => void) => frames.push(callback))
})

afterEach(() => vi.unstubAllGlobals())

// Runs the callbacks of one animation frame.
function frame(): void {
  const due = frames
  frames = []
  for (const callback of due) callback()
}

test('the opacity dips below 1 for two frames, then is as it was', () => {
  style.opacity = '1'
  repaint()
  expect(style.opacity).toBe('0.999')
  frame()
  expect(style.opacity).toBe('0.999')
  frame()
  expect(style.opacity).toBe('1')
})

test('a request while a repaint runs adds none and the opacity still comes back', () => {
  repaint()
  repaint()
  frame()
  repaint()
  frame()
  expect(style.opacity).toBe('')
  expect(frames).toEqual([])
  repaint()
  expect(style.opacity).toBe('0.999')
})
