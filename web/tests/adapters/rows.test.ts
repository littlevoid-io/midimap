// @vitest-environment happy-dom
// What the adapters share for drags: the owners of a folder, the marks, the ghost.
import { expect, test, vi } from 'vitest'
import { Marks } from '../../src/adapters/marks.ts'
import { folderOwners, folderRow } from '../../src/adapters/rows.ts'
import type { Param } from '../../src/host/adapter.ts'

function param(id: string): Param {
  return { id, label: id, style: 'float' }
}

const PARAMS = ['scene:radius', 'scene/glow:samples', 'scene/glow/shape:mode', 'scene/glow:on', 'scene/tint:hue']

test('a folder carries its owner and those of the folders inside it with params, in panel order', () => {
  const params = PARAMS.map(param)
  expect(folderOwners(params, 'scene/glow')).toEqual(['scene/glow', 'scene/glow/shape'])
  expect(folderOwners(params, 'scene')).toEqual(['scene', 'scene/glow', 'scene/glow/shape', 'scene/tint'])
  expect(folderOwners(params, 'scene/glo')).toEqual([])
})

test('the row of a folder carries owners and no targets; none without params', () => {
  const [element, bar] = [document.createElement('div'), document.createElement('div')]
  const row = folderRow(PARAMS.map(param), 'scene/glow/shape', element, bar)
  expect(row).toEqual({ element, bar, targets: [], owners: ['scene/glow/shape'] })
  expect(folderRow(PARAMS.map(param), 'scene/fx', element, bar)).toBe(null)
})

test('one element is marked at a time; the sheet goes with the marks', () => {
  const marks = new Marks()
  const [first, second] = [document.createElement('div'), document.createElement('div')]
  expect(document.adoptedStyleSheets.length).toBe(1)
  marks.set(first)
  marks.set(second, 'ghost')
  expect([first.getAttribute('data-midimap-drag'), second.getAttribute('data-midimap-drag')]).toEqual([null, 'ghost'])
  marks.destroy()
  expect([second.hasAttribute('data-midimap-drag'), document.adoptedStyleSheets.length]).toEqual([false, 0])
})

test('the ghost is the element, outlined while Chrome takes it, held where it was grabbed', () => {
  vi.useFakeTimers()
  const marks = new Marks()
  const element = document.createElement('div')
  element.getBoundingClientRect = () => ({ left: 100, top: 50, width: 200, height: 20 }) as DOMRect
  const setDragImage = vi.fn()
  marks.ghost({ clientX: 104, clientY: 61, dataTransfer: { setDragImage } } as unknown as DragEvent, element)
  expect([setDragImage.mock.calls, element.getAttribute('data-midimap-drag')]).toEqual([[[element, 4, 11]], 'ghost'])
  vi.runAllTimers()
  expect(element.hasAttribute('data-midimap-drag')).toBe(false)
  marks.destroy()
  vi.useRealTimers()
})
