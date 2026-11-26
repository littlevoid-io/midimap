import { expect, test, vi } from 'vitest'
import { FakeXl3, OTHERS, PORTS } from '../../src/dev/xl3.ts'
import { clockOf, Midi } from '../../src/host/midi.ts'

function midi(xl3 = new FakeXl3()) {
  const received: [number[], number][] = []
  const changed = vi.fn()
  const device = new Midi(
    async () => xl3.access(),
    (message, time) => received.push([message, time]),
    changed,
  )
  return { xl3, device, received, changed }
}

test('the ports named by the host open; input arrives with its time on the clock of the worker', async () => {
  const { xl3, device, received } = midi()
  expect(await device.open(PORTS)).toEqual({ connected: true, note: '' })
  xl3.move(0xbf, 13, 64, 1500)
  expect(received).toEqual([[[0xbf, 13, 64], clockOf(1500)]])
  expect(clockOf(1500)).toBeCloseTo((performance.timeOrigin + 1500) / 1000, 6)
})

test('messages of the host go to the output', async () => {
  const { xl3, device } = midi()
  await device.open(PORTS)
  device.send([
    [0x9f, 12, 0],
    [0xf0, 0x00, 0x20, 0x29, 0xf7],
  ])
  expect(xl3.sent).toEqual([
    [0x9f, 12, 0],
    [0xf0, 0x00, 0x20, 0x29, 0xf7],
  ])
})

test('the scan names every connected port of the device, in the order Web MIDI lists them', async () => {
  const { xl3, device } = midi()
  expect(await device.scan()).toEqual({
    inputs: [OTHERS.inputs[0], PORTS[0]],
    outputs: [OTHERS.outputs[0], PORTS[1], ...OTHERS.outputs.slice(1)],
    note: '',
  })
  xl3.plug(false)
  expect(await device.scan()).toEqual({ inputs: [], outputs: [], note: '' })
})

test('ports that are not there do not connect', async () => {
  const { device } = midi()
  expect(await device.open(['nothing', 'nowhere'])).toEqual({ connected: false, note: '' })
})

test('without Web MIDI with SysEx the device tells why', async () => {
  const device = new Midi(
    () => Promise.reject(new Error('Permission denied')),
    () => {},
    () => {},
  )
  expect(await device.open(PORTS)).toEqual({ connected: false, note: 'no Web MIDI with SysEx: Permission denied' })
  expect(await device.scan()).toEqual({ inputs: [], outputs: [], note: 'no Web MIDI with SysEx: Permission denied' })
})

test('a closed device forwards no input and sends nothing', async () => {
  const { xl3, device, received } = midi()
  await device.open(PORTS)
  device.close()
  xl3.move(0xbf, 13, 64)
  device.send([[0x9f, 12, 0]])
  expect([received, xl3.sent]).toEqual([[], []])
})

test('a device plugged or unplugged is a change of each of its ports; opening a port is not', async () => {
  const { xl3, device, changed } = midi()
  await device.open(PORTS)
  await device.open(PORTS)
  expect(changed).not.toHaveBeenCalled()
  xl3.plug(false)
  expect(changed).toHaveBeenCalledTimes(2 + OTHERS.inputs.length + OTHERS.outputs.length)
})

test('opening ports closes those open before', async () => {
  const { xl3, device } = midi()
  await device.open(PORTS)
  expect(xl3.opened()).toEqual(PORTS)
  await device.open([OTHERS.inputs[0]!, OTHERS.outputs[0]!])
  expect(xl3.opened()).toEqual([OTHERS.inputs[0], OTHERS.outputs[0]])
  device.close()
  expect(xl3.opened()).toEqual(['', ''])
})
