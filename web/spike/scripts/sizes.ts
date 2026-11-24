// Prints the size of every file of `dist/`: raw, gzip (level 9) and brotli (quality 11), in KiB.
import { readdirSync, readFileSync } from 'node:fs'
import { join, relative } from 'node:path'
import { brotliCompressSync, constants, gzipSync } from 'node:zlib'
import { SPIKE } from '../build/paths.ts'

const DIST = join(SPIKE, 'dist')
const BROTLI = { params: { [constants.BROTLI_PARAM_QUALITY]: 11 } }

function sizes(file: string): number[] {
  const data = readFileSync(file)
  return [data.length, gzipSync(data, { level: 9 }).length, brotliCompressSync(data, BROTLI).length]
}

function line(name: string, values: number[]): string {
  return [name.padEnd(44), ...values.map((value) => (value / 1024).toFixed(0).padStart(8))].join(' ')
}

const files = readdirSync(DIST, { recursive: true, withFileTypes: true }).filter((entry) => entry.isFile())
const rows = files.map((entry) => {
  const path = join(entry.parentPath, entry.name)
  return { name: relative(DIST, path).replaceAll('\\', '/'), values: sizes(path) }
})
const total = rows.reduce((sum, row) => sum.map((value, i) => value + (row.values[i] ?? 0)), [0, 0, 0])
const lines = [line('file (KiB)', []) + '      raw     gzip   brotli', ...rows.map((row) => line(row.name, row.values))]
process.stdout.write([...lines, line('total', total), ''].join('\n'))
