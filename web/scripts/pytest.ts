// Runs the midimap pytest suite inside Pyodide under Node, on the repo files (mounted, not copied). pytest comes from
// Pyodide's package set, downloaded at test time; it is not part of the page bundle. Arguments go to pytest.
// Left out: the tests of code that runs only in TouchDesigner (`comp`, `panel`, `base`, `weblink`, `export`); CPython
// runs them (`uv run pytest`). A name that is no file of `tests/` stops the run, so the list cannot go stale.
import { existsSync } from 'node:fs'
import { resolve } from 'node:path'
import { loadPyodide } from 'pyodide'
import { REPO } from '../build/paths.ts'

const MOUNT = '/repo'

const TOUCHDESIGNER = [
  'test_access.py',
  'test_controls.py',
  'test_devpars.py',
  'test_export.py',
  'test_keys.py',
  'test_loading.py',
  'test_logging.py',
  'test_mouse.py',
  'test_pars.py',
  'test_place.py',
  'test_preset_folder.py',
  'test_share.py',
  'test_size.py',
  'test_stall.py',
  'test_support.py',
  'test_targets.py',
  'test_view.py',
  'test_weblink_claims.py',
  'test_weblink_link.py',
]

const missing = TOUCHDESIGNER.filter((name) => !existsSync(resolve(REPO, 'tests', name)))
if (missing.length) throw new Error(`not in tests/: ${missing.join(', ')}`)
const IGNORED = TOUCHDESIGNER.map((name) => `--ignore=tests/${name}`)

const RUN = `
import os, sys
import pytest
sys.dont_write_bytecode = True
os.chdir(${JSON.stringify(MOUNT)})
code = int(pytest.main(["-q", "-p", "no:cacheprovider", "-rfEs", *ARGUMENTS, "tests"]))
`

const started = performance.now()
const pyodide = await loadPyodide()
await pyodide.loadPackage('pytest')
pyodide.FS.mkdirTree(MOUNT)
pyodide.FS.mount(pyodide.FS.filesystems.NODEFS, { root: REPO }, MOUNT)
pyodide.globals.set('ARGUMENTS', pyodide.toPy([...IGNORED, ...process.argv.slice(2)]))
pyodide.runPython(RUN)
const code = pyodide.globals.get('code') as number
process.stdout.write(`pyodide ${pyodide.version}, ${((performance.now() - started) / 1000).toFixed(1)} s\n`)
process.exitCode = code
