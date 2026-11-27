import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { createRequire } from 'node:module'
import { dirname, resolve } from 'node:path'
import subsetFont from 'subset-font'
import type { Plugin } from 'vite'
import { GLYPHS } from './src/glyphs.ts'

// The installed `material-symbols`, wherever the workspace put it.
const SOURCE = createRequire(import.meta.url).resolve('material-symbols/material-symbols-rounded.woff2')
// Gitignored; `src/styles.css` loads it and the build inlines it.
const TARGET = 'generated/symbols.woff2'

// Writes the Material Symbols font (Rounded, variable: 5 MB) cut to the glyphs of `src/glyphs.ts` before the build;
// harfbuzz keeps the variation axes (`FILL`, `wght`, `GRAD`, `opsz`).
export function symbols(): Plugin {
  let root = ''
  return {
    name: 'symbols',
    configResolved(config) {
      root = config.root
    },
    async buildStart() {
      const font = await subsetFont(await readFile(SOURCE), GLYPHS, { targetFormat: 'woff2' })
      await mkdir(dirname(resolve(root, TARGET)), { recursive: true })
      await writeFile(resolve(root, TARGET), font)
    },
  }
}
