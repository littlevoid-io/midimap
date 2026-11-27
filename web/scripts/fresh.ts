// Fails when a generated file differs from a fresh build: runs every build, compares the files it writes with those
// there before, then puts the files back as they were. A generated file is one line in BUILDS. Run from `web/`.
import { execSync } from 'node:child_process'
import { existsSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from 'node:fs'
import { join, relative, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

// The command that builds the files (run in `web/`), and the files or folders it writes, relative to `web/`.
const BUILDS: [string, string[]][] = [
  ['uv run --no-project python ../spec/generate.py', ['../spec/curves.json', '../src/midimap/core/spec.py']],
  ['uv run --no-project python ../spec/record.py', ['../spec/traces']],
  ['npm run types', ['src/protocol.ts']],
  ['npm run build', ['../src/midimap/td/panel/panel.html']],
]

const WEB = fileURLToPath(new URL('..', import.meta.url))

// Contents by path, of every file below the outputs.
type Files = Map<string, Buffer>

function listed(output: string): string[] {
  const path = resolve(WEB, output)
  if (!existsSync(path)) return []
  if (!statSync(path).isDirectory()) return [path]
  const names = readdirSync(path, { recursive: true, encoding: 'utf8' })
  return names.map((name) => join(path, name)).filter((file) => statSync(file).isFile())
}

function read(outputs: string[]): Files {
  return new Map(outputs.flatMap(listed).map((file) => [file, readFileSync(file)]))
}

function differing(before: Files, after: Files): string[] {
  const paths = new Set([...before.keys(), ...after.keys()])
  return [...paths].filter((path) => {
    const old = before.get(path)
    const built = after.get(path)
    return !old || !built || !old.equals(built)
  })
}

function restore(before: Files, outputs: string[]): void {
  for (const file of outputs.flatMap(listed)) if (!before.has(file)) rmSync(file)
  for (const [file, content] of before) writeFileSync(file, content)
}

const outputs = BUILDS.flatMap(([, paths]) => paths)
const before = read(outputs)
let stale: string[] = []
try {
  for (const [command] of BUILDS) execSync(command, { cwd: WEB, stdio: 'inherit' })
  stale = differing(before, read(outputs))
} finally {
  restore(before, outputs)
}
for (const path of stale) process.stderr.write(`stale: ${relative(WEB, path)}\n`)
if (stale.length > 0) process.stderr.write(`Build them again: ${BUILDS.map(([command]) => command).join('; ')}\n`)
else process.stdout.write(`fresh: ${before.size} generated files\n`)
process.exitCode = stale.length > 0 ? 1 : 0
