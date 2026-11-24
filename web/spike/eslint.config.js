// The rules of the panel (`../eslint.config.js`); `dist/` holds the build and the Pyodide runtime.
import panel from '../eslint.config.js'

export default [{ ignores: ['dist/'] }, ...panel]
