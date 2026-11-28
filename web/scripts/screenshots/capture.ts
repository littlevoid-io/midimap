// One shot (`shots.ts`): a browser context of its own with a fixed viewport, scale, colour scheme, locale and time
// zone, reduced motion; the page in its fixture state, the bundled fonts loaded, the steps taken, then a PNG with
// animations stopped and the caret hidden. Breaches of the page rules (`guard.ts`) fail the shot. `hosts.ts` takes
// its composition the same way (`guarded`, `still`).
import type { Browser, BrowserContextOptions, Page } from 'playwright'
import type { ToHost } from '../../src/protocol.ts'
import { denyMidi, guard } from './guard.ts'
import type { Shot, Step } from './shots.ts'

export const PAGE = '/scripts/screenshots/page.html'
const SCALE = 2
// ms for the answers of the fixture host (each a `setTimeout`) and the layout after them.
const SETTLE_MS = 100
// A point of the header padding: the pointer rests there, over nothing that hovers.
const REST = { x: 1, y: 1 }
// Where a `menu` step clicks in its element: a menu opens at the pointer, so from the top left corner it covers less
// of the row it was opened from.
const MENU_AT = { x: 8, y: 4 }
// px around the elements of an area.
const MARGIN = 8
// A box in CSS px.
type Rectangle = { x: number; y: number; width: number; height: number }
const FONTS = [
  '400 12px "IBM Plex Sans"',
  '500 12px "IBM Plex Sans"',
  '12px "IBM Plex Mono"',
  '24px "Material Symbols Rounded"',
]

function optionsOf({ viewport, scheme }: Pick<Shot, 'viewport' | 'scheme'>): BrowserContextOptions {
  const fixed = { locale: 'en-US', timezoneId: 'UTC', reducedMotion: 'reduce', serviceWorkers: 'block' } as const
  return { ...fixed, viewport, deviceScaleFactor: SCALE, colorScheme: scheme }
}

export async function settle(page: Page): Promise<void> {
  await page.evaluate(
    (ms) =>
      new Promise<void>((done) =>
        setTimeout(() => requestAnimationFrame(() => requestAnimationFrame(() => done())), ms),
      ),
    SETTLE_MS,
  )
}

// Loads the fonts of the panel, which are bundled; fails on one that does not load.
export async function loadFonts(page: Page): Promise<void> {
  const missing = await page.evaluate(async (fonts) => {
    await Promise.all(fonts.map((font) => document.fonts.load(font)))
    await document.fonts.ready
    return fonts.filter((font) => !document.fonts.check(font))
  }, FONTS)
  if (missing.length) throw new Error(`fonts not loaded: ${missing.join(', ')}`)
}

async function open(page: Page, origin: string, shot: Shot): Promise<void> {
  const query = new URLSearchParams(shot.query)
  query.set('variant', shot.variant)
  await page.goto(`${origin}${PAGE}?${query}`)
  await page.locator('[data-control]').first().waitFor()
  await loadFonts(page)
  await page.mouse.move(REST.x, REST.y)
  await settle(page)
}

async function take(page: Page, step: Step): Promise<void> {
  if ('host' in step)
    await page.evaluate(
      (message) => (globalThis as unknown as { host(message: ToHost): void }).host(message),
      step.host,
    )
  else if ('hover' in step) await page.hover(step.hover)
  else if ('wait' in step) await page.locator(step.wait).waitFor({ state: 'attached' })
  else {
    if ('click' in step) await page.click(step.click)
    else await page.click(step.menu, { button: 'right', position: MENU_AT })
    await page.mouse.move(REST.x, REST.y)
  }
  await settle(page)
}

// The box around the elements of `selectors`, in whole CSS px, with MARGIN.
async function boxOf(page: Page, selectors: string[]): Promise<Rectangle> {
  const boxes = await Promise.all(selectors.map((selector) => page.locator(selector).boundingBox()))
  if (boxes.some((box) => !box)) throw new Error(`no box for ${selectors.join(', ')}`)
  const found = boxes.filter((box) => box !== null)
  const x = Math.floor(Math.min(...found.map((box) => box.x)) - MARGIN)
  const y = Math.floor(Math.min(...found.map((box) => box.y)) - MARGIN)
  const right = Math.ceil(Math.max(...found.map((box) => box.x + box.width)) + MARGIN)
  const bottom = Math.ceil(Math.max(...found.map((box) => box.y + box.height)) + MARGIN)
  return { x, y, width: right - x, height: bottom - y }
}

// The PNG of the page, or of `clip` in it, animations stopped and the caret hidden.
export async function still(page: Page, clip?: Rectangle): Promise<Buffer> {
  return page.screenshot({ clip, animations: 'disabled', caret: 'hide', scale: 'device' })
}

// The PNG `work` takes of a page in a browser context of its own, guarded (`guard.ts`), at the viewport and colour
// scheme of `shot`.
export async function guarded(
  browser: Browser,
  origin: string,
  shot: Pick<Shot, 'name' | 'viewport' | 'scheme'>,
  work: (page: Page) => Promise<Buffer>,
): Promise<Buffer> {
  const context = await browser.newContext(optionsOf(shot))
  try {
    const breaches = await guard(context, origin)
    const page = await context.newPage()
    await denyMidi(page)
    const image = await work(page)
    if (breaches.length) throw new Error(`${shot.name}: ${breaches.join('; ')}`)
    return image
  } finally {
    await context.close()
  }
}

// The PNG of `shot`, from the page at `origin`.
export async function capture(browser: Browser, origin: string, shot: Shot): Promise<Buffer> {
  return guarded(browser, origin, shot, async (page) => {
    await open(page, origin, shot)
    for (const step of shot.steps) await take(page, step)
    return still(page, shot.area === 'page' ? undefined : await boxOf(page, shot.area))
  })
}
