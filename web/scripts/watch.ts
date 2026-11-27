// `npm run library:watch`, after one `npm run library`: both builds of the package again on each change, for an app
// that links the package (`npm link`). The browser entries keep `dist/runtime` and the declarations (no empty
// `dist/`); the worker build watches the Python files of `midimap.zip` too (`rolldown.config.ts`). Stop with Ctrl+C.
import { spawn } from 'node:child_process'

const BUILDS = [
  'vite build --config vite.library.ts --watch --emptyOutDir=false',
  'rolldown -c rolldown.config.ts --watch',
]

for (const command of BUILDS) spawn(command, { shell: true, stdio: 'inherit' })
