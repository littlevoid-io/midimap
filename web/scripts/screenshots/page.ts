// The page of `npm run screenshots` (`page.html`): the panel as the whole page with the fixture host, as
// `fixture.html` shows it, or with the browser host of a device (`?device=<id>`, `host.ts`), and the variant of the
// shot (`?variant=<name>`, `variants.ts`) laid over each message of the host. `host(message)` in the page sends a
// message of the page to the host, as the panel does; the fixture's `device(control, position)` moves a control at
// the device.
import { FixtureTransport } from '../../src/dev/fixture'
import { mountPanel } from '../../src/panel'
import type { ToHost, ToPage } from '../../src/protocol'
import type { Transport, TransportEvents } from '../../src/transport'
import { DeviceHost } from './host'
import { VARIANTS, type VariantName } from './variants'

class VariantTransport implements Transport {
  constructor(
    private readonly inner: Transport,
    private readonly variant: (message: ToPage) => ToPage,
  ) {}

  connect(events: TransportEvents): void {
    this.inner.connect({
      receive: (message) => events.receive(this.variant(message)),
      closed: (reason) => events.closed(reason),
    })
  }

  send(message: ToHost): void {
    this.inner.send(message)
  }

  disconnect(): void {
    this.inner.disconnect()
  }
}

const query = new URLSearchParams(location.search)
const name = query.get('variant') ?? ''
if (!(name in VARIANTS)) throw new Error(`no variant ${name}`)
const device = query.get('device')
const inner = device ? new DeviceHost(device) : new FixtureTransport()
const transport = new VariantTransport(inner, VARIANTS[name as VariantName])
Object.assign(globalThis, { host: (message: ToHost) => transport.send(message) })
mountPanel(document.getElementById('app') as HTMLElement, transport, { page: true })
