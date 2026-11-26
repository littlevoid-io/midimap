import { expect, test } from 'vitest'
import type { Endpoint, FromWorker, Input, ToWorker } from '../../src/host/messages.ts'
import type { Bridge } from '../../src/host/worker/python.ts'
import { Runtime, type Timing } from '../../src/host/worker/runtime.ts'
import { Server } from '../../src/host/worker/serve.ts'

// A bridge that answers each input with `outputs[kind]` and keeps the inputs.
function bridge(outputs: Record<string, unknown[]> = {}): Bridge & { inputs: (Input & { now: number })[] } {
  const inputs: (Input & { now: number })[] = []
  return {
    inputs,
    handle(text) {
      const input = JSON.parse(text)
      if (input.kind === 'broken') throw new Error('broken input')
      inputs.push(input)
      return JSON.stringify(outputs[input.kind] ?? [])
    },
  }
}

function timing(): Timing & { timers: [number, () => void][]; frames: (() => void)[] } {
  const timers: [number, () => void][] = []
  const frames: (() => void)[] = []
  return {
    timers,
    frames,
    now: () => 42,
    later: (seconds, call) => timers.push([seconds, call]),
    frame: (call) => frames.push(call),
  }
}

test('each input gets the time of the runtime, and its outputs go to the page', () => {
  const posted: FromWorker[] = []
  const python = bridge({ act: [{ kind: 'status', status: 'ready' }] })
  new Runtime(python, timing(), (message) => posted.push(message)).handle({ kind: 'act', action: 'page.next' })
  expect(python.inputs).toEqual([{ kind: 'act', action: 'page.next', now: 42 }])
  expect(posted).toEqual([{ kind: 'status', status: 'ready' }])
})

test('a timer of the host fires its id when it is due', () => {
  const clock = timing()
  const python = bridge({ reconnect: [{ kind: 'later', id: 7, seconds: 0.5 }] })
  new Runtime(python, clock, () => {}).handle({ kind: 'reconnect' })
  expect(clock.timers.map(([seconds]) => seconds)).toEqual([0.5])
  clock.timers[0]?.[1]()
  expect(python.inputs.at(-1)).toEqual({ kind: 'fire', id: 7, now: 42 })
})

test('a frame end the host asks for comes back as the input frame, and no other', () => {
  const clock = timing()
  const python = bridge({ reconnect: [{ kind: 'frame' }] })
  const runtime = new Runtime(python, clock, () => {})
  runtime.handle({ kind: 'reconnect' })
  runtime.handle({ kind: 'save' })
  expect(clock.frames).toHaveLength(1)
  clock.frames[0]?.()
  expect(python.inputs.map((input) => input.kind)).toEqual(['reconnect', 'save', 'frame'])
})

test('a failed input goes to the page as an error', () => {
  const posted: FromWorker[] = []
  new Runtime(bridge(), timing(), (message) => posted.push(message)).handle({ kind: 'broken' } as unknown as Input)
  expect(posted).toEqual([{ kind: 'error', message: 'broken input' }])
})

test('the server boots on start, loads the host and then takes what waited', async () => {
  const python = bridge()
  const posted: FromWorker[] = []
  const endpoint: Endpoint<FromWorker, ToWorker> = { postMessage: (message) => posted.push(message), onmessage: null }
  new Server(endpoint, async () => ({ bridge: python, times: { runtime: 1, sources: 2 } }), timing())
  const send = (data: ToWorker) => endpoint.onmessage?.(new MessageEvent('message', { data }))
  send({ kind: 'start', base: '', config: {} as never })
  send({ kind: 'connect' })
  await new Promise((resolve) => setTimeout(resolve))
  expect(python.inputs.map((input) => input.kind)).toEqual(['load', 'connect'])
  expect(posted[0]).toMatchObject({ kind: 'ready', times: { runtime: 1, sources: 2 } })
})
