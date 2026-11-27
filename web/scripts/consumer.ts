// The tarball check: packs the package as `npm pack` does for a release (`prepack` builds it), installs the tarball
// into an app of its own outside the repo, type-checks the app's imports of every entry against the declarations,
// builds it with the Vite plugin, and starts the Python side from what the build emitted (`consumer/`). Nothing is
// published: the registry is only read, for the peers. Usage: `node scripts/consumer.ts [folder]` (default: a folder
// in the system temp folder); the folder is emptied first.
import { spawnSync } from 'node:child_process'
import { mkdirSync, readdirSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { isAbsolute, relative, resolve } from 'node:path'
import { REPO, WEB } from '../build/paths.ts'
import { checkEmitted, checkExports, checkPython } from './consumer/checks.ts'
import { writeProject } from './consumer/project.ts'

const INSTALL = 'npm install --no-audit --no-fund --prefer-offline --loglevel=error'

function run(command: string, folder: string): void {
  const result = spawnSync(command, { cwd: folder, shell: true, stdio: 'inherit' })
  if (result.status !== 0) throw new Error(`${command}: exit code ${result.status}`)
}

// The folder of the app: outside the repo, so nothing of the repo resolves for it.
function folderOf(argument: string | undefined): string {
  const folder = resolve(argument ?? `${tmpdir()}/midimap-consumer`)
  const inside = relative(REPO, folder)
  if (!inside.startsWith('..') && !isAbsolute(inside)) throw new Error(`${folder} is inside the repo`)
  rmSync(folder, { recursive: true, force: true })
  mkdirSync(folder, { recursive: true })
  return folder
}

function pack(folder: string): string {
  run(`npm pack --silent --pack-destination ${JSON.stringify(folder)}`, WEB)
  const tarball = readdirSync(folder).find((name) => name.endsWith('.tgz'))
  if (!tarball) throw new Error('npm pack wrote no tarball')
  return tarball
}

async function step(name: string, action: () => void | Promise<void>): Promise<void> {
  const started = performance.now()
  await action()
  process.stdout.write(`${name}: ${((performance.now() - started) / 1000).toFixed(1)} s\n`)
}

const started = performance.now()
const folder = folderOf(process.argv[2])
let tarball = ''
await step('pack', () => {
  tarball = pack(folder)
})
await step('install', () => {
  writeProject(folder, tarball)
  run(INSTALL, folder)
  checkExports(folder)
})
await step('type check', () => run('npx tsc -p .', folder))
await step('build', () => {
  run('npx vite build', folder)
  checkEmitted(folder)
})
await step('python', () => checkPython(folder))
process.stdout.write(`${tarball} in ${folder}: ${((performance.now() - started) / 1000).toFixed(1)} s\n`)
