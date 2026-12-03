// The transport to TouchDesigner: the web link (`src/weblink`) to the address of the page, whose query carries the
// key of the session. The link reconnects with backoff, and in the panel's Web Render TOP it reports the cursor and
// the size of the page.
import { PageLink } from './weblink/weblink'
import type { ToHost, ToPage } from './protocol'
import type { Transport, TransportEvents } from './transport'

const CLOSED =
  'not connected: the panel is off, the address lacks ?key= with the key of this session, ' +
  'or it says http or https where the panel serves the other (HTTPS)'

export class SocketTransport implements Transport {
  private link: PageLink<ToPage, ToHost> | null = null

  // The host closed the socket, or never opened it: it is gone, or the address lacks the key. The link tries again.
  connect(events: TransportEvents): void {
    this.link = new PageLink({
      url: `${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/${location.search}`,
      receive: (message) => events.receive(message),
      closed: () => events.closed(CLOSED),
    })
  }

  send(message: ToHost): void {
    this.link?.send(message)
  }

  disconnect(): void {
    this.link?.close()
    this.link = null
  }
}
