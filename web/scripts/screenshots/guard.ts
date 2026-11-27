// The rules of the page under a shot, which are rules of the panel: no request and no socket to another origin than
// its own, no Web MIDI (a real controller may be attached). A request or socket elsewhere is refused, the MIDI
// permission is denied, and `requestMIDIAccess` refuses as well; each breach is recorded, and the shot fails on it.
import type { BrowserContext, Page } from 'playwright'

// The function of the page that reports a breach (`exposeFunction`).
const BREACH = 'screenshotBreach'
const MIDI = `Object.defineProperty(Navigator.prototype, 'requestMIDIAccess', {
  value() {
    ${BREACH}('requestMIDIAccess')
    return Promise.reject(new DOMException('No Web MIDI in a screenshot', 'NotAllowedError'))
  },
})`

// Guards every page of `context`; the breaches land in the list it returns.
export async function guard(context: BrowserContext, origin: string): Promise<string[]> {
  const breaches: string[] = []
  const host = new URL(origin).host
  await context.route(
    (url) => url.origin !== origin,
    (route) => {
      breaches.push(`request to ${route.request().url()}`)
      return route.abort('blockedbyclient')
    },
  )
  await context.routeWebSocket(
    (url) => url.host !== host,
    (socket) => {
      breaches.push(`socket to ${socket.url()}`)
      return socket.close()
    },
  )
  await context.exposeFunction(BREACH, (breach: string) => breaches.push(breach))
  await context.addInitScript(MIDI)
  return breaches
}

// Denies the MIDI permission, with and without SysEx, in the browser context of `page`. The session stays attached:
// Chromium drops its permission overrides when it detaches.
export async function denyMidi(page: Page): Promise<void> {
  const session = await page.context().newCDPSession(page)
  const { targetInfo } = await session.send('Target.getTargetInfo')
  const browserContextId = targetInfo.browserContextId
  for (const sysex of [false, true])
    await session.send('Browser.setPermission', {
      permission: { name: 'midi', sysex },
      setting: 'denied',
      browserContextId,
    })
}
