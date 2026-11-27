// The page side of the web link (`README.md`): a socket to a TouchDesigner Web Server DAT that reconnects with backoff
// (`partysocket/ws`), says hello on every connect and hands the host's messages to the page. The page of a Web Render
// TOP gets a claim call from the host (`globalThis.weblink.claim`); it claims the role `panel` over its socket and from
// then on reports its CSS cursor and the size it painted at, and repaints when the host asks (`link.repaint`). Messages
// of type `link.*` belong to the link.
import ReconnectingWebSocket from 'partysocket/ws'
import { CursorWatch } from './cursor'
import { repaint } from './repaint'
import { SizeWatch, type Painted } from './size'

export const VERSION = 1
const PREFIX = 'link.'
// Reconnects wait 1 s, then 1.5 times longer each try, up to 10 s. Nothing is queued while closed: a message of an
// old connection would be stale.
const RECONNECT = {
  minReconnectionDelay: 1000,
  reconnectionDelayGrowFactor: 1.5,
  maxReconnectionDelay: 10000,
  maxEnqueuedMessages: 0,
}

export interface Options<In> {
  url: string
  // Each message of the host, after the welcome.
  receive: (message: In) => void
  // The host welcomed this connection: it sends its state now.
  ready?: () => void
  // The connection closed; the link connects again.
  closed?: () => void
  // A stand-in for the browser's WebSocket (tests).
  WebSocket?: unknown
}

declare global {
  var weblink: { claim(code: string): void } | undefined
}

// Connects to the host at `url` (ws://...), now and after every drop.
export class PageLink<In, Out> {
  private readonly socket: ReconnectingWebSocket
  private watch: CursorWatch | null = null
  private sizes: SizeWatch | null = null

  // The claim receiver is set before the socket opens: no claim call can come before it.
  constructor(private readonly options: Options<In>) {
    globalThis.weblink = { claim: this.claim }
    this.socket = new ReconnectingWebSocket(options.url, undefined, {
      ...RECONNECT,
      WebSocket: options.WebSocket,
    })
    this.socket.addEventListener('open', this.opened)
    this.socket.addEventListener('message', this.received)
    this.socket.addEventListener('close', this.dropped)
  }

  // Sent only while connected; dropped otherwise.
  send(message: Out): void {
    this.post(message)
  }

  close(): void {
    this.watch?.stop()
    this.sizes?.stop()
    this.socket.close()
    globalThis.weblink = undefined
  }

  private opened = (): void => this.post({ type: 'link.hello', version: VERSION })

  private received = (event: MessageEvent<string>): void => {
    const message = JSON.parse(event.data)
    if (!String(message.type).startsWith(PREFIX)) this.options.receive(message)
    else if (message.type === 'link.welcome') this.options.ready?.()
    else if (message.type === 'link.repaint') repaint()
  }

  private dropped = (): void => this.options.closed?.()

  // The host asks the page of its Web Render TOP to claim. Every claim reports the cursor and the size again: the
  // host may have forgotten them with an older connection.
  private claim = (code: string): void => {
    if (this.socket.readyState !== ReconnectingWebSocket.OPEN) return
    this.post({ type: 'link.claim', code })
    this.watch ??= new CursorWatch(this.pointed)
    this.watch.resend()
    this.sizes ??= new SizeWatch(this.sized)
    this.sizes.resend()
  }

  private pointed = (name: string): void => this.post({ type: 'link.cursor', name })

  private sized = (size: Painted): void => this.post({ type: 'link.size', ...size })

  private post(message: unknown): void {
    this.socket.send(JSON.stringify(message))
  }
}
