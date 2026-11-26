// @vitest-environment happy-dom
// What the adapters share for drags: the targets of a folder, the outline, the ghost.
import { expect, test, vi } from 'vitest'
import { ghost, Marks } from '../../src/adapters/marks.ts'
import { folderTargets } from '../../src/adapters/rows.ts'
import type { Param } from '../../src/host/adapter.ts'

function param(id: string): Param {
  return { id, label: id, style: 'float' }
}

test('a folder carries its own targets in panel order, not those of the folders inside it', () => {
  const params = ['scene:radius', 'scene/glow:samples', 'scene/glow/shape:mode', 'scene/glow:on'].map(param)
  expect(folderTargets(params, 'scene/glow')).toEqual(['scene/glow:samples', 'scene/glow:on'])
  expect(folderTargets(params, 'scene')).toEqual(['scene:radius'])
  expect(folderTargets(params, 'scene/glo')).toEqual([])
})

test('one element is outlined at a time; the sheet goes with the marks', () => {
  const marks = new Marks()
  const [first, second] = [document.createElement('div'), document.createElement('div')]
  expect(document.adoptedStyleSheets.length).toBe(1)
  marks.set(first)
  marks.set(second, 'grab')
  expect([first.getAttribute('data-midimap-drag'), second.getAttribute('data-midimap-drag')]).toEqual([null, 'grab'])
  marks.destroy()
  expect([second.hasAttribute('data-midimap-drag'), document.adoptedStyleSheets.length]).toEqual([false, 0])
})

test('the ghost is the element, held where it was grabbed', () => {
  const element = document.createElement('div')
  element.getBoundingClientRect = () => ({ left: 100, top: 50, width: 200, height: 20 }) as DOMRect
  const setDragImage = vi.fn()
  ghost({ clientX: 104, clientY: 61, dataTransfer: { setDragImage } } as unknown as DragEvent, element)
  expect(setDragImage.mock.calls).toEqual([[element, 4, 11]])
})
