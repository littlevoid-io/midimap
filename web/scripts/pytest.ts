// Runs the mapper pytest suite inside Pyodide under Node, on the repo files (mounted, not copied). pytest comes from
// Pyodide's package set, downloaded at test time; it is not part of the page bundle. Arguments go to pytest.
import { loadPyodide } from 'pyodide'
import { REPO } from '../build/paths.ts'

const MOUNT = '/repo'

const RUN = `
import glob, os, sys
import pytest
sys.dont_write_bytecode = True
os.chdir(${JSON.stringify(MOUNT)})
files = sorted(glob.glob("modules/littlelib/tests/test_mapper_*.py"))
code = int(pytest.main(["-q", "-p", "no:cacheprovider", "-rfEs", *ARGUMENTS, *files]))
`

const started = performance.now()
const pyodide = await loadPyodide()
await pyodide.loadPackage('pytest')
pyodide.FS.mkdirTree(MOUNT)
pyodide.FS.mount(pyodide.FS.filesystems.NODEFS, { root: REPO }, MOUNT)
pyodide.globals.set('ARGUMENTS', pyodide.toPy(process.argv.slice(2)))
pyodide.runPython(RUN)
const code = pyodide.globals.get('code') as number
process.stdout.write(`pyodide ${pyodide.version}, ${((performance.now() - started) / 1000).toFixed(1)} s\n`)
process.exitCode = code
