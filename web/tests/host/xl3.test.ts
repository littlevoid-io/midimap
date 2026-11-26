import { expect, test } from 'vitest'
import { DAW_ON, FakeXl3, IDENTITY, IDENTITY_REQUEST, OTHERS, PORTS } from '../../src/dev/xl3.ts'
import { Midi } from '../../src/host/midi.ts'

// A host on its own fake: the messages its input received.
async function host(xl3: FakeXl3, ports: [string, string] = PORTS): Promise<{ device: Midi; received: number[][] }> {
  const received: number[][] = []
  const device = new Midi(
    async () => xl3.access(),
    (message) => received.push(message),
    () => {},
  )
  await device.open(ports)
  return { device, received }
}

function until(done: () => boolean): Promise<void> {
  return new Promise((resolve) => {
    const check = () => (done() ? resolve() : setTimeout(check))
    check()
  })
}

test('fakes on one channel are one device: an identity answer reaches every host', async () => {
  const [first, second] = [new FakeXl3(), new FakeXl3()]
  const channels = [new BroadcastChannel('xl3-test'), new BroadcastChannel('xl3-test')]
  first.share(channels[0]!)
  second.share(channels[1]!)
  const [asking, other] = [await host(first), await host(second)]
  asking.device.send([IDENTITY_REQUEST])
  await until(() => other.received.length > 0)
  expect([asking.received, other.received]).toEqual([[IDENTITY], [IDENTITY]])
  for (const channel of channels) channel.close()
})

test('only the DAW port answers; every output keeps what it was sent', async () => {
  const xl3 = new FakeXl3()
  const plain = await host(xl3, [OTHERS.inputs[0]!, OTHERS.outputs[0]!])
  plain.device.send([DAW_ON, IDENTITY_REQUEST])
  await new Promise((resolve) => setTimeout(resolve))
  expect([plain.received, xl3.sent]).toEqual([[], [DAW_ON, IDENTITY_REQUEST]])
})
