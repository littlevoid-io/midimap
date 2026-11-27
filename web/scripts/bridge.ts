// Replays recorded event traces (`spec/traces`) through the browser host, to show that its ports behave as the ports
// in memory the traces were recorded on: Pyodide in Node with the files of `midimap.zip`, the worker and page sides of
// the host in this process (`bridge/player.ts`). Each input must change what the trace says, seen from the page
// (`bridge/observer.ts`). Then a device of tables only (`bridge/devices.ts`) and the automatic device of an app's
// device folder (`bridge/automatic.ts`). Run from `web/`: `npm run test:bridge`.
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { isDeepStrictEqual } from 'node:util'
import { loadPyodide } from 'pyodide'
import { REPO } from '../build/paths.ts'
import { archive } from '../build/sources.ts'
import { unpack } from '../src/host/worker/python.ts'
import { checkAutomatic } from './bridge/automatic.ts'
import { checkDevice, writeDevice } from './bridge/devices.ts'
import { Observer, type Observed } from './bridge/observer.ts'
import { Player, type Setup, type Step } from './bridge/player.ts'

// The traces whose inputs a browser app has (no field set by a host program, relight or load).
const TRACES = ['move', 'bind', 'groups', 'follow', 'pages', 'layers', 'presets', 'undo', 'sharing', 'detect', 'actions']
// The pages a start tells: the page connects (`welcome`) and gets its state.
const START = ['welcome', 'state', 'bindings']
// The store fields the page keeps.
const FIELDS = ['page', 'layer', 'preset', 'mode']
// The map text of the rows of a setup, as `spec/trace.py` builds its table.
const MAP = `
import json
from midimap.core.defaults import defaults
from midimap.core.presets import cellsText, textCells
from midimap.core.profile import bindable, parseProfile
from midimap.core.rows import Row, toCells
from midimap.devices.catalog import profile

def mapText(text):
    setup = json.loads(text)
    controls = bindable(parseProfile(textCells(profile(setup["device"]).read_text())))
    return cellsText(toCells((defaults(controls) if setup["defaults"] else []) + [Row(**row) for row in setup["rows"]]))

mapText
`

// Why `actual` pages are not those `expected`; empty when they are. At the start: any `welcome`, `state` and
// `bindings`.
function pages(expected: unknown[] | null, actual: { type: string }[]): string {
  if (expected === null) {
    const other = actual.find((message) => !START.includes(message.type))
    return other ? `unexpected ${other.type} message` : ''
  }
  const index = actual.findIndex((message, i) => !isDeepStrictEqual(message, expected[i]))
  if (index >= 0) return `unexpected ${actual[index]?.type} message ${index}`
  return actual.length === expected.length ? '' : `missing ${JSON.stringify(expected[actual.length]).slice(0, 200)}`
}

// What the page sees of `expected`: no state table, the store fields it keeps.
function seen(expected: Observed): Observed {
  const kinds = Object.entries(expected).filter(([kind]) => !['cells', 'pages', 'store'].includes(kind))
  const fields = Object.entries((expected.store ?? {}) as Observed).filter(([key]) => FIELDS.includes(key))
  return { ...Object.fromEntries(kinds), ...(fields.length > 0 ? { store: Object.fromEntries(fields) } : {}) }
}

// At the start the pages get only `welcome`, `state` and `bindings`, in another order: the browser host reads the presets before
// the device answers the open of its ports, as TouchDesigner does (`StartPresets`); the trace player reads none.
function compare(actual: Observed, expected: Observed, start: boolean): string {
  const { pages: actualPages = [], ...rest } = actual
  if (!isDeepStrictEqual(rest, seen(expected)))
    return `${JSON.stringify(rest)}\n  expected ${JSON.stringify(seen(expected))}`
  return pages(start ? null : ((expected.pages ?? []) as unknown[]), actualPages as { type: string }[])
}

const pyodide = await loadPyodide()
const files = archive()
unpack(pyodide, files)
writeDevice(pyodide)
const mapText = pyodide.runPython(MAP) as (text: string) => string
let failed = 0
for (const name of TRACES) {
  const trace = JSON.parse(readFileSync(resolve(REPO, 'spec/traces', `${name}.json`), 'utf8'))
  const player = new Player(pyodide, files, trace.setup as Setup, mapText(JSON.stringify(trace.setup)))
  const observer = new Observer(player)
  await player.start(trace.setup.answer)
  let failure = compare(observer.observe(), trace.start, true)
  let step = -1
  for (const { in: input, out } of trace.steps as { in: Step; out: Observed }[]) {
    if (failure) break
    step++
    await player.play(input)
    failure = compare(observer.observe(), out, false)
  }
  failed += failure ? 1 : 0
  process.stdout.write(
    failure ? `fail ${name}, ${step < 0 ? 'start' : `step ${step}`}: ${failure}\n` : `pass ${name}\n`,
  )
}
process.stdout.write(`${TRACES.length - failed} of ${TRACES.length} traces pass through the browser host\n`)
const device = checkDevice(pyodide, files)
process.stdout.write(device ? `fail device of tables only: ${device}\n` : 'pass device of tables only\n')
const automatic = checkAutomatic(pyodide, files)
process.stdout.write(automatic ? `fail automatic device: ${automatic}\n` : 'pass automatic device of the app\n')
process.exitCode = failed > 0 || device || automatic ? 1 : 0
