// The images of the panel in the docs, from the fixture host: no device, no TouchDesigner, no network. Starts the dev
// server (`screenshots/server.ts`), takes each shot of `screenshots/shots.ts` in Chromium (`screenshots/capture.ts`),
// then the composition `HOSTS` (`screenshots/hosts.ts`), and writes `docs/screenshots/<name>.png`; a PNG there of no
// shot is deleted. Usage, from `web/`:
// `npm run screenshots [-- --out <folder>] [-- --check]`. `--out`: write there instead. `--check`: fail first when the
// PNGs in `docs/screenshots` are not those of the shots (a shot without its image, an image without its shot).
import { mkdirSync, readdirSync, rmSync, writeFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { parseArgs } from 'node:util'
import { chromium, type Browser } from 'playwright'
import { REPO } from '../build/paths.ts'
import { capture, PAGE } from './screenshots/capture.ts'
import { compose } from './screenshots/hosts.ts'
import { ORIGIN, startServer, stopServer } from './screenshots/server.ts'
import { HOSTS, SHOTS } from './screenshots/shots.ts'

const DOCS = resolve(REPO, 'docs/screenshots')
// The colour profile of the output, whatever the display of the machine.
const ARGUMENTS = ['--force-color-profile=srgb', '--disable-lcd-text']
// Each image by name and how it is taken.
type Take = [name: string, take: (browser: Browser) => Promise<Buffer>]
const TAKES: Take[] = [
  ...SHOTS.map((shot): Take => [shot.name, (browser) => capture(browser, ORIGIN, shot)]),
  [HOSTS.name, (browser) => compose(browser, ORIGIN, HOSTS)],
]
const NAMES = new Set(TAKES.map(([name]) => `${name}.png`))

function pngsIn(folder: string): string[] {
  return readdirSync(folder).filter((file) => file.endsWith('.png'))
}

// Exits with code 1 when the committed PNGs are not those of the shots.
function checkNames(): void {
  const found = new Set(pngsIn(DOCS))
  const missing = [...NAMES].filter((file) => !found.has(file))
  const extra = [...found].filter((file) => !NAMES.has(file))
  if (!missing.length && !extra.length) return
  for (const file of missing) process.stderr.write(`stale: docs/screenshots/${file} is missing\n`)
  for (const file of extra) process.stderr.write(`stale: docs/screenshots/${file} is no image of shots.ts\n`)
  process.stderr.write('Take them again: npm run screenshots (in web/), then commit docs/screenshots\n')
  process.exit(1)
}

async function shootAll(browser: Browser, folder: string): Promise<void> {
  for (const [name, take] of TAKES) {
    const started = performance.now()
    writeFileSync(resolve(folder, `${name}.png`), await take(browser))
    process.stdout.write(`${name}.png: ${((performance.now() - started) / 1000).toFixed(1)} s\n`)
  }
  for (const file of pngsIn(folder).filter((file) => !NAMES.has(file))) rmSync(resolve(folder, file))
}

const { values } = parseArgs({ options: { out: { type: 'string', default: DOCS }, check: { type: 'boolean' } } })
const started = performance.now()
if (values.check) checkNames()
const folder = resolve(values.out)
mkdirSync(folder, { recursive: true })
const server = await startServer(PAGE)
try {
  const browser = await chromium.launch({ args: ARGUMENTS })
  await shootAll(browser, folder).finally(() => browser.close())
} finally {
  await stopServer(server)
}
process.stdout.write(`${TAKES.length} images in ${folder}: ${((performance.now() - started) / 1000).toFixed(1)} s\n`)
