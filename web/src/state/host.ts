// The host of the panel: TouchDesigner, over the web link (`utils/weblink`) at the address of the page. The link
// reconnects with backoff, and in the panel's Web Render TOP it reports the cursor. Only this module talks to the
// host; a host in the browser (TS core, Web MIDI) replaces it. Messages: `spec/protocol.json`.
import { PageLink } from '../../../../../utils/weblink/weblink'
import type { ToHost, ToPage } from '../protocol'

let link: PageLink<ToPage, ToHost> | null = null

export function send(message: ToHost): void {
  link?.send(message)
}

// Opens the link: `receive` gets every message of the host. `closed` is called when the host is gone, or when it
// closed a socket without the key of its session (the query of the address). The link then tries again.
export function connect(receive: (message: ToPage) => void, closed: () => void): void {
  link = new PageLink({ url: `ws://${location.host}/${location.search}`, receive, closed })
}
