import { expect, test } from 'vitest'
import { FakeXl3, OTHERS, PORTS } from '../../src/dev/xl3.ts'
import { Client } from '../../src/host/client.ts'
import { AUTOMATIC, type MapperEvents } from '../../src/host/mapper.ts'
import type { Endpoint, FromWorker, ToWorker } from '../../src/host/messages.ts'
import { ObjectAdapter } from '../../src/host/objects.ts'
import { createStored } from '../../src/host/store.ts'
import type { ToPage } from '../../src/protocol.ts'

const FLAGS = {
  Active: true,
  Followselection: false,
  Followclosegaps: true,
  Changemarks: true,
  Paneldriveinedit: true,
  Panelhardwarepositions: true,
}

function client(events: Partial<MapperEvents> = {}) {
  const posted: ToWorker[] = []
  const endpoint: Endpoint<ToWorker, FromWorker> = { postMessage: (message) => posted.push(message), onmessage: null }
  const xl3 = new FakeXl3()
  const items = new Map<string, string>()
  const storage = { getItem: (key: string) => items.get(key) ?? null, setItem: () => {}, removeItem: () => {} }
  const store = createStored(storage)
  const mapper = new Client({ endpoint, store, access: async () => xl3.access(), events, clock: () => 7 })
  const receive = (message: FromWorker) => endpoint.onmessage?.(new MessageEvent('message', { data: message }))
  return { mapper, posted, xl3, receive }
}

test('messages before the start wait for it; the start carries the params of the adapters', () => {
  const { mapper, posted } = client()
  mapper.add(new ObjectAdapter('synth', { gain: { style: 'float', value: 0.5 } }))
  mapper.act('page.next')
  expect(posted).toEqual([])
  mapper.start('/midimap/', { driver: 'lcxl3', relative: false, ports: AUTOMATIC, flags: FLAGS })
  expect(posted.map((message) => message.kind)).toEqual(['start', 'params', 'active', 'act'])
  const start = posted[0]
  expect(start?.kind === 'start' && start.config.params).toEqual([
    { style: 'float', value: 0.5, id: 'synth:gain', label: 'gain', group: '' },
  ])
})

test('a scan request is answered with the port names of the device and its id', async () => {
  const { mapper, posted, receive } = client()
  mapper.start('', { driver: 'lcxl3', relative: false, ports: AUTOMATIC, flags: FLAGS })
  receive({ kind: 'scan', id: 2 })
  await new Promise((resolve) => setTimeout(resolve))
  expect(posted.at(-1)).toEqual({
    kind: 'scanned',
    id: 2,
    inputs: [OTHERS.inputs[0], PORTS[0]],
    outputs: [OTHERS.outputs[0], PORTS[1], ...OTHERS.outputs.slice(1)],
    note: '',
  })
})

test('the ports open go to the app', () => {
  const ports: string[][] = []
  const { receive } = client({ ports: (open) => ports.push(open) })
  receive({ kind: 'ports', ports: PORTS })
  expect(ports).toEqual([PORTS])
})

test('an open request opens the ports and is answered with its id', async () => {
  const { mapper, posted, receive } = client()
  mapper.start('', { driver: 'lcxl3', relative: false, ports: AUTOMATIC, flags: FLAGS })
  receive({ kind: 'open', id: 3, ports: PORTS })
  await new Promise((resolve) => setTimeout(resolve))
  expect(posted.at(-1)).toEqual({ kind: 'opened', id: 3, connected: true, note: '' })
})

test('device messages go to the device, its input to the worker with its time', async () => {
  const { mapper, posted, receive, xl3 } = client()
  mapper.start('', { driver: 'lcxl3', relative: false, ports: AUTOMATIC, flags: FLAGS })
  receive({ kind: 'open', id: 1, ports: PORTS })
  await new Promise((resolve) => setTimeout(resolve))
  receive({ kind: 'device', messages: [[0x9f, 12, 127]] })
  xl3.move(0xbf, 13, 1)
  expect(xl3.sent).toEqual([[0x9f, 12, 127]])
  expect(posted.at(-1)).toEqual({ kind: 'midi', message: [0xbf, 13, 1], time: 7 })
})

test('messages for the pages reach the panel; the store and the adapters get theirs', () => {
  const { mapper, receive } = client()
  const adapter = new ObjectAdapter('synth', { gain: { style: 'float', value: 0.5 } })
  mapper.add(adapter)
  const panel: ToPage[] = []
  mapper.transport.connect({ receive: (message) => panel.push(message), closed: () => {} })
  receive({ kind: 'panel', message: { type: 'leave' } })
  receive({ kind: 'write', values: { 'synth:gain': 0.25 } })
  receive({ kind: 'stored', map: 'control\ttarget\n' })
  expect(panel).toEqual([{ type: 'leave' }])
  expect(adapter.read('synth:gain')).toBe(0.25)
  expect(mapper.store.getState().map).toBe('control\ttarget\n')
})

test('a bind call goes to the worker; a reveal of the worker to the adapter', () => {
  const { mapper, posted, receive } = client()
  const adapter = new ObjectAdapter('synth', { 'osc/gain': { style: 'float', value: 0.5 } })
  const opened: string[] = []
  Object.assign(adapter, { open: (owner: string) => opened.push(owner) })
  mapper.add(adapter)
  mapper.start('', { driver: 'lcxl3', relative: false, ports: AUTOMATIC, flags: FLAGS })
  mapper.bind(['synth/osc:gain'], 'k2')
  receive({ kind: 'reveal', owners: ['synth/osc'] })
  expect(posted.at(-1)).toEqual({ kind: 'bind', targets: ['synth/osc:gain'], control: 'k2' })
  expect(opened).toEqual(['synth/osc'])
})

test('an error before the host runs rejects ready', async () => {
  const { mapper, receive } = client()
  receive({ kind: 'error', message: 'no mapper.zip' })
  await expect(mapper.ready).rejects.toThrow('no mapper.zip')
})
