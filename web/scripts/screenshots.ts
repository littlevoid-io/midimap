// The images of the panel in the docs, from the fixture host: no device, no TouchDesigner, no network. Starts the dev
// server (`screenshots/server.ts`), takes each shot of `screenshots/shots.ts` in Chromium (`screenshots/capture.ts`)
// and writes `docs/screenshots/<name>.png`; a PNG there of no shot is deleted. Usage, from `web/`:
// `npm run screenshots [-- --out <folder>] [-- --check]`. `--out`: write there instead. `--check`: fail first when the
// PNGs in `docs/screenshots` are not those of the shots (a shot without its image, an image without its shot).
import { mkdirSync, readdirSync, rmSync, writeFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { parseArgs } from 'node:util'
import { chromium, type Browser } from 'playwright'
import { REPO } from '../build/paths.ts'
import { capture, PAGE } from './screenshots/capture.ts'
import { ORIGIN, startServer, stopServer } from './screenshots/server.ts'
import { SHOTS } from './screenshots/shots.ts'

const DOCS = resolve(REPO, 'docs/screenshots')
// The colour profile of the output, whatever the display of the machine.
const ARGUMENTS = ['--force-color-profile=srgb', '--disable-lcd-text']

function pngsIn(folder: string): string[] {
  return readdirSync(folder).filter((file) => file.endsWith('.png'))
}

// Exits with code 1 when the committed PNGs are not those of the shots.
function checkNames(): void {
  const expected = new Set(SHOTS.map((shot) => `${shot.name}.png`))
  const found = new Set(pngsIn(DOCS))
  const missing = [...expected].filter((file) => !found.has(file))
  const extra = [...found].filter((file) => !expected.has(file))
  if (!missing.length && !extra.length) return
  for (const file of missing) process.stderr.write(`stale: docs/screenshots/${file} is missing\n`)
  for (const file of extra) process.stderr.write(`stale: docs/screenshots/${file} is no shot of shots.ts\n`)
  process.stderr.write('Take them again: npm run screenshots (in web/), then commit docs/screenshots\n')
  process.exit(1)
}

async function shootAll(browser: Browser, folder: string): Promise<void> {
  for (const shot of SHOTS) {
    const started = performance.now()
    writeFileSync(resolve(folder, `${shot.name}.png`), await capture(browser, ORIGIN, shot))
    process.stdout.write(`${shot.name}.png: ${((performance.now() - started) / 1000).toFixed(1)} s\n`)
  }
  const names = new Set(SHOTS.map((shot) => `${shot.name}.png`))
  for (const file of pngsIn(folder).filter((file) => !names.has(file))) rmSync(resolve(folder, file))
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
process.stdout.write(`${SHOTS.length} shots in ${folder}: ${((performance.now() - started) / 1000).toFixed(1)} s\n`)
