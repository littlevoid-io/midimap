// @vitest-environment happy-dom
import { expect, test } from 'vitest'
import { Client } from '../../src/host/client.ts'
import { endDrag, startDrag } from '../../src/host/drags.ts'
import { AUTOMATIC, FLAGS } from '../../src/host/midimap.ts'
import type { Endpoint, FromWorker, ToWorker } from '../../src/host/messages.ts'
import { createStored } from '../../src/host/store.ts'

const STORAGE = { getItem: () => null, setItem: () => {}, removeItem: () => {} }

function mounted() {
  const posted: ToWorker[] = []
  const endpoint: Endpoint<ToWorker, FromWorker> = { postMessage: (message) => posted.push(message), onmessage: null }
  const client = new Client({ endpoint, store: createStored(STORAGE), access: () => Promise.reject(new Error('none')) })
  client.start('/', { driver: 'lcxl3', relative: false, ports: AUTOMATIC, flags: FLAGS })
  const element = document.createElement('div')
  element.getBoundingClientRect = () => ({ left: 100, top: 50, width: 200, height: 100 }) as DOMRect
  const release = client.transport.mount(element)
  return { posted: () => posted.slice(1), element, release }
}

function fire(element: HTMLElement, kind: string, x = 0, y = 0): Event {
  const event = Object.assign(new Event(kind, { cancelable: true }), { clientX: x, clientY: y })
  element.dispatchEvent(event)
  return event
}

test('a row dragged over the mounted panel marks, points and drops at (u, v) from its bottom left', () => {
  const { posted, element } = mounted()
  startDrag({ dataTransfer: null } as DragEvent, ['synth/osc:pitch'])
  expect(fire(element, 'dragenter').defaultPrevented).toBe(true)
  fire(element, 'dragover', 150, 125)
  fire(element, 'drop', 200, 100)
  endDrag()
  expect(posted()).toEqual([
    { kind: 'drag', items: { targets: ['synth/osc:pitch'], owners: [] } },
    { kind: 'point', u: 0.25, v: 0.25 },
    { kind: 'drop', items: { targets: ['synth/osc:pitch'], owners: [] }, u: 0.5, v: 0.5 },
  ])
})

test('another drag passes; after unmount nothing is taken', () => {
  const { posted, element, release } = mounted()
  expect(fire(element, 'dragenter').defaultPrevented).toBe(false)
  release()
  startDrag({ dataTransfer: null } as DragEvent, ['synth/osc:pitch'])
  fire(element, 'dragenter')
  endDrag()
  expect(posted()).toEqual([])
})

test('a folder drops its owners, one group each in the core', () => {
  const { posted, element } = mounted()
  startDrag({ dataTransfer: null } as DragEvent, [], ['synth/osc', 'synth/osc/env'])
  fire(element, 'dragenter')
  fire(element, 'drop', 100, 150)
  endDrag()
  const items = { targets: [], owners: ['synth/osc', 'synth/osc/env'] }
  expect(posted()).toEqual([
    { kind: 'drag', items },
    { kind: 'drop', items, u: 0, v: 0 },
  ])
})
