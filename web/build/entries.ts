// The browser entries of the package `@littlevoid/midimap` (`exports` of `package.json`), and the packages it leaves to
// the app: its dependencies and peers. `vite.library.ts` builds the entries, `rolldown.config.ts` their declarations.
export const ENTRIES = {
  index: 'src/index.ts',
  dialkit: 'src/adapters/dialkit.ts',
  'lil-gui': 'src/adapters/lilgui.ts',
  tweakpane: 'src/adapters/tweakpane.ts',
  testing: 'src/dev/xl3.ts',
}

export const EXTERNAL =
  /^(zustand|lil-gui|dialkit|@littlevoid\/little-dialkit|tweakpane|@tweakpane\/core|vite|pyodide)(\/.*)?$|^node:/
