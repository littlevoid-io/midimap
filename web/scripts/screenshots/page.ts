// The page of `npm run screenshots` (`page.html`): the panel as the whole page with the fixture host, as
// `fixture.html` shows it, and the variant of the shot (`?variant=<name>`, `variants.ts`) laid over each message of
// the host. `host(message)` in the page sends a message of the page to the fixture host, as the panel does; the
// fixture's `device(control, position)` moves a control at the device.
import { FixtureTransport } from '../../src/dev/fixture'
import { mountPanel } from '../../src/panel'
import type { ToHost, ToPage } from '../../src/protocol'
import type { Transport, TransportEvents } from '../../src/transport'
import { VARIANTS, type VariantName } from './variants'

class VariantTransport implements Transport {
  private readonly fixture = new FixtureTransport()

  constructor(private readonly variant: (message: ToPage) => ToPage) {}

  connect(events: TransportEvents): void {
    this.fixture.connect({
      receive: (message) => events.receive(this.variant(message)),
      closed: (reason) => events.closed(reason),
    })
  }

  send(message: ToHost): void {
    this.fixture.send(message)
  }

  disconnect(): void {
    this.fixture.disconnect()
  }
}

const name = new URLSearchParams(location.search).get('variant') ?? ''
if (!(name in VARIANTS)) throw new Error(`no variant ${name}`)
const transport = new VariantTransport(VARIANTS[name as VariantName])
Object.assign(globalThis, { host: (message: ToHost) => transport.send(message) })
mountPanel(document.getElementById('app') as HTMLElement, transport, { page: true })
