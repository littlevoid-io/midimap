// The wheel of the Python package, as `uv build` makes it for PyPI, in a temporary folder; the package build packs
// `midimap.zip` from its entries (`sources.ts`), so npm and PyPI ship the same Python files. About 1 s.
import { spawnSync } from 'node:child_process'
import { mkdtempSync, readdirSync, readFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { unzipSync } from 'fflate'
import type { Entries } from './archive.ts'
import { REPO } from './paths.ts'

function build(folder: string): string {
  const result = spawnSync('uv', ['build', '--wheel', '--quiet', '--out-dir', folder, REPO], { stdio: 'inherit' })
  if (result.status !== 0) throw new Error(`uv build: exit code ${result.status}`)
  const wheels = readdirSync(folder).filter((name) => name.endsWith('.whl'))
  if (wheels.length !== 1) throw new Error(`uv build wrote ${wheels.length} wheels`)
  return join(folder, wheels[0]!)
}

// The entries of a fresh wheel: archive path -> content.
export function wheelEntries(): Entries {
  const folder = mkdtempSync(join(tmpdir(), 'midimap-wheel-'))
  try {
    return new Map(Object.entries(unzipSync(new Uint8Array(readFileSync(build(folder))))))
  } finally {
    rmSync(folder, { recursive: true, force: true })
  }
}
