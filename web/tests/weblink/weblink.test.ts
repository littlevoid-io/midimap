// The page side of the web link (`weblink.ts`) on a stand-in socket: the claim receiver before the socket, the hello
// on every connect, the welcome, host messages, claims before and after the socket opens, a drop and its reconnect.
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import { PageLink, VERSION } from '../../src/weblink/weblink'

class Socket extends EventTarget {
  static readonly CONNECTING = 0
  static readonly OPEN = 1
  static readonly CLOSING = 2
  static readonly CLOSED = 3
  static made: Socket[] = []
  readyState = Socket.CONNECTING
  binaryType = 'blob'
  sent: unknown[] = []

  constructor() {
    super()
    Socket.made.push(this)
  }

  send(text: string): void {
    this.sent.push(JSON.parse(text))
  }

  open(): void {
    this.readyState = Socket.OPEN
    this.dispatchEvent(new Event('open'))
  }

  deliver(message: object): void {
    this.dispatchEvent(new MessageEvent('message', { data: JSON.stringify(message) }))
  }

  // The host closed the socket, or went away.
  close(): void {
    this.readyState = Socket.CLOSED
    this.dispatchEvent(new Event('close'))
  }
}

const HELLO = { type: 'link.hello', version: VERSION }
let link: PageLink<object, object>
const style = { opacity: '' }
const received: object[] = []
const events: string[] = []

beforeEach(async () => {
  vi.useFakeTimers()
  vi.stubGlobal('addEventListener', () => undefined)
  vi.stubGlobal('removeEventListener', () => undefined)
  vi.stubGlobal('requestAnimationFrame', () => 0)
  vi.stubGlobal('cancelAnimationFrame', () => undefined)
  vi.stubGlobal('document', { body: { style } })
  Socket.made = []
  received.length = events.length = 0
  link = new PageLink({
    url: 'ws://127.0.0.1:9981/?key=k',
    receive: (message) => received.push(message),
    ready: () => events.push('ready'),
    closed: () => events.push('closed'),
    WebSocket: Socket,
  })
  expect(Socket.made).toEqual([])
  await vi.advanceTimersByTimeAsync(0)
})

afterEach(() => {
  link.close()
  vi.unstubAllGlobals()
  vi.useRealTimers()
})

test('the claim receiver is set before the socket, which says hello when it opens', () => {
  expect(globalThis.weblink).toBeDefined()
  Socket.made[0].open()
  expect(Socket.made[0].sent).toEqual([HELLO])
})

test('the welcome makes the link ready; host messages go to the page, other link messages do not', () => {
  Socket.made[0].open()
  Socket.made[0].deliver({ type: 'link.welcome', version: VERSION })
  Socket.made[0].deliver({ type: 'state', page: 1 })
  Socket.made[0].deliver({ type: 'link.unknown' })
  expect(events).toEqual(['ready'])
  expect(received).toEqual([{ type: 'state', page: 1 }])
})

test('a repaint request of the host dims the body for two frames and is no host message', () => {
  Socket.made[0].open()
  Socket.made[0].deliver({ type: 'link.welcome', version: VERSION })
  Socket.made[0].deliver({ type: 'link.repaint' })
  expect(style.opacity).toBe('0.999')
  expect(received).toEqual([])
})

test('a claim before the socket opens is dropped; each claim after it is sent', () => {
  globalThis.weblink?.claim('early')
  Socket.made[0].open()
  globalThis.weblink?.claim('one')
  globalThis.weblink?.claim('two')
  link.send({ type: 'select', controls: [] })
  expect(Socket.made[0].sent).toEqual([
    HELLO,
    { type: 'link.claim', code: 'one' },
    { type: 'link.claim', code: 'two' },
    { type: 'select', controls: [] },
  ])
})

test('a dropped socket connects again after a delay and says hello again; nothing sent meanwhile is kept', async () => {
  Socket.made[0].open()
  Socket.made[0].close()
  link.send({ type: 'select', controls: [] })
  expect(events).toEqual(['closed'])
  await vi.advanceTimersByTimeAsync(999)
  expect(Socket.made.length).toBe(1)
  await vi.advanceTimersByTimeAsync(1)
  Socket.made[1].open()
  expect(Socket.made[1].sent).toEqual([HELLO])
})

test('a closed link removes its claim receiver', () => {
  link.close()
  expect(globalThis.weblink).toBeUndefined()
})
