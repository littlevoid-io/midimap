import { expect, test } from 'vitest'
import type { ToWorker } from '../../src/host/messages.ts'
import { ObjectAdapter } from '../../src/host/objects.ts'
import { Targets } from '../../src/host/targets.ts'

function synth(): ObjectAdapter {
  return new ObjectAdapter('synth', {
    'osc/pitch': { style: 'float', low: 20, high: 2000, value: 440 },
    'osc/shape': { style: 'menu', options: ['sine', 'saw'], value: 0 },
    gain: { style: 'float', label: 'Gain', value: 0.5 },
  })
}

function registry(): { targets: Targets; posted: ToWorker[] } {
  const posted: ToWorker[] = []
  return { targets: new Targets((message) => posted.push(message)), posted }
}

test('an object adapter names its targets by panel, folder and key', () => {
  expect(
    synth()
      .params()
      .map((param) => [param.id, param.label, param.group]),
  ).toEqual([
    ['synth/osc:pitch', 'pitch', 'osc'],
    ['synth/osc:shape', 'shape', 'osc'],
    ['synth:gain', 'Gain', ''],
  ])
})

test('an added adapter sends its params with their values', () => {
  const { targets, posted } = registry()
  targets.add(synth())
  const params = posted.find((message) => message.kind === 'params')
  expect(params?.kind === 'params' && params.params.map((param) => [param.id, param.value])).toEqual([
    ['synth/osc:pitch', 440],
    ['synth/osc:shape', 0],
    ['synth:gain', 0.5],
  ])
})

test('the actions of an adapter go after its params as flagged pulses; a write runs one', () => {
  const { targets, posted } = registry()
  const fired: [string, number][] = []
  targets.add({
    params: () => [{ id: 'synth:gain', label: 'Gain', style: 'float' }],
    actions: () => [{ id: 'synth:version.save', label: 'Save', group: 'Versions' }],
    read: () => 0,
    write: (id, value) => void fired.push([id, value]),
    watch: () => () => {},
    active: () => null,
  })
  const params = posted.find((message) => message.kind === 'params')
  expect(params?.kind === 'params' && params.params.at(-1)).toEqual({
    id: 'synth:version.save',
    label: 'Save',
    group: 'Versions',
    style: 'pulse',
    action: true,
    value: 0,
  })
  targets.write({ 'synth:version.save': 1 })
  expect(fired).toEqual([['synth:version.save', 1]])
})

test('a value the user changes goes to the host, a value the host wrote does not go back', () => {
  const { targets, posted } = registry()
  const adapter = synth()
  targets.add(adapter)
  posted.length = 0
  targets.write({ 'synth:gain': 0.25 })
  expect(adapter.read('synth:gain')).toBe(0.25)
  adapter.set('gain', 0.75)
  expect(posted).toEqual([{ kind: 'values', values: { 'synth:gain': 0.75 } }])
})

test('the active folder of the adapter is the owner Follow maps', () => {
  const { targets, posted } = registry()
  const adapter = synth()
  targets.add(adapter)
  adapter.activate('osc')
  expect(targets.active()).toBe('synth/osc')
  expect(posted.at(-1)).toEqual({ kind: 'active', owner: 'synth/osc' })
})

test('a removed adapter takes its params and its watch with it', () => {
  const { targets, posted } = registry()
  const adapter = synth()
  targets.add(adapter)()
  expect(posted.at(-1)).toEqual({ kind: 'params', params: [] })
  posted.length = 0
  adapter.set('gain', 0.1)
  expect(posted).toEqual([])
})

test('two params with one target are refused', () => {
  const { targets } = registry()
  targets.add(synth())
  expect(() => targets.add(synth())).toThrow('Two params are named synth/osc:pitch')
})

test('a value the adapter rounds on a write is not sent back; a later change is', () => {
  const { targets, posted } = registry()
  const adapter = synth()
  const write = adapter.write.bind(adapter)
  adapter.write = (target, value) => write(target, Math.round(value * 10) / 10)
  targets.add(adapter)
  posted.length = 0
  targets.write({ 'synth:gain': 0.33 })
  adapter.set('gain', 0.3)
  adapter.set('gain', 0.4)
  expect(posted).toEqual([{ kind: 'values', values: { 'synth:gain': 0.4 } }])
})

test('an owner the host opens is shown by the adapter that has it', () => {
  const { targets } = registry()
  const adapter = synth()
  const opened: string[] = []
  Object.assign(adapter, { open: (owner: string) => opened.push(owner) })
  targets.add(adapter)
  targets.reveal(['synth/osc', 'other'])
  expect(opened).toEqual(['synth/osc'])
})
