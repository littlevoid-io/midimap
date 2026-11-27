// The composition of `HOSTS` (`shots.ts`): the panel shot of each frame as a PNG (`capture`), then `hosts.html`, the
// drawn frames, with each PNG placed in its frame as a data URL (no request), taken like a shot (`guarded`, `still`).
import type { Browser, Page } from 'playwright'
import { capture, guarded, loadFonts, settle, still } from './capture.ts'
import type { Composition, Frame } from './shots.ts'

const PAGE = '/scripts/screenshots/hosts.html'

async function panelsOf(browser: Browser, origin: string, composition: Composition): Promise<Record<Frame, string>> {
  const frames = Object.entries(composition.frames) as [Frame, Composition['viewport']][]
  const panels: Partial<Record<Frame, string>> = {}
  for (const [frame, viewport] of frames) {
    const image = await capture(browser, origin, { ...composition.shot, viewport })
    panels[frame] = `data:image/png;base64,${image.toString('base64')}`
  }
  return panels as Record<Frame, string>
}

// Sets the image of each frame (`data-panel`) and waits until all are decoded.
async function place(page: Page, panels: Record<Frame, string>): Promise<void> {
  await page.evaluate(async (sources) => {
    const images = Object.entries(sources).map(([frame, source]) => {
      const image = document.querySelector<HTMLImageElement>(`[data-panel="${frame}"]`)
      if (!image) throw new Error(`no frame ${frame}`)
      image.src = source
      return image.decode()
    })
    await Promise.all(images)
  }, panels)
}

// The PNG of `composition`, from the pages at `origin`.
export async function compose(browser: Browser, origin: string, composition: Composition): Promise<Buffer> {
  const panels = await panelsOf(browser, origin, composition)
  const canvas = { name: composition.name, viewport: composition.viewport, scheme: composition.shot.scheme }
  return guarded(browser, origin, canvas, async (page) => {
    await page.goto(`${origin}${PAGE}`)
    await loadFonts(page)
    await place(page, panels)
    await settle(page)
    return still(page)
  })
}
