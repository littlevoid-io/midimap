// The app of the tarball check (`consumer.ts`): a Vite project of its own that depends on the packed tarball and on
// the peers the entries import, at the versions this package is developed with. `src/main.ts` imports every browser
// entry; `vite.config.ts` the Vite plugin, which packs the device folder `devices/pad` of the app.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { WEB } from '../../build/paths.ts'

export const NAME = '@littlevoid/midimap'
// The packages the consumer adds beside the peers: the compiler and the types the declarations of Vite read.
const TOOLS = ['typescript', '@types/node', '@tweakpane/core']

interface Manifest {
  peerDependencies: Record<string, string>
  devDependencies: Record<string, string>
  exports: Record<string, unknown>
}

export function manifest(folder: string = WEB): Manifest {
  return JSON.parse(readFileSync(join(folder, 'package.json'), 'utf-8')) as Manifest
}

function dependencies(tarball: string): Record<string, string> {
  const own = manifest()
  const names = [...Object.keys(own.peerDependencies), ...TOOLS]
  return { [NAME]: `file:./${tarball}`, ...Object.fromEntries(names.map((name) => [name, own.devDependencies[name]!])) }
}

// The entries a page imports: every export but the Vite plugin and the manifest.
export function browserEntries(exports: Record<string, unknown>): string[] {
  const paths = Object.keys(exports).filter((path) => path !== './vite' && path !== './package.json')
  return paths.map((path) => (path === '.' ? NAME : `${NAME}/${path.slice(2)}`))
}

function main(entries: string[]): string {
  const imports = entries.map((entry, i) => `import * as entry${i} from '${entry}'`)
  const list = entries.map((_, i) => `entry${i}`).join(', ')
  return `${imports.join('\n')}\n\ndocument.title = [${list}].map((entry) => Object.keys(entry).length).join()\n`
}

const CONFIG = `import { defineConfig } from 'vite'
import { midimap } from '${NAME}/vite'

export default defineConfig({ plugins: [midimap()], logLevel: 'warn', build: { chunkSizeWarningLimit: 4096 } })
`

const TSCONFIG = {
  compilerOptions: {
    target: 'ES2022',
    module: 'ESNext',
    moduleResolution: 'bundler',
    lib: ['ES2022', 'DOM', 'DOM.Iterable'],
    types: ['node'],
    strict: true,
    noEmit: true,
    skipLibCheck: false,
  },
  include: ['src', 'vite.config.ts'],
}

// Writes the project into `folder`, which holds `tarball`.
export function writeProject(folder: string, tarball: string): void {
  const files = {
    'package.json': JSON.stringify({
      name: 'consumer',
      private: true,
      type: 'module',
      dependencies: dependencies(tarball),
    }),
    'tsconfig.json': JSON.stringify(TSCONFIG),
    'vite.config.ts': CONFIG,
    'index.html': '<!doctype html>\n<script type="module" src="/src/main.ts"></script>\n',
    'src/main.ts': main(browserEntries(manifest().exports)),
    'devices/pad/profile.tsv': 'control\tkind\trow\tcol\tsource\tindex\nk1\tencoder\t1\t1\tch1ctrl1\t1\n',
    'devices/pad/driver.tsv': 'setting\tvalue\nname\tPad\nport\tPAD\n',
  }
  mkdirSync(join(folder, 'src'), { recursive: true })
  mkdirSync(join(folder, 'devices', 'pad'), { recursive: true })
  for (const [path, text] of Object.entries(files)) writeFileSync(join(folder, path), text)
}
