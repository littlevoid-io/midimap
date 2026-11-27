// The controls of a device as its `profile.tsv` lays them out (`docs/formats.md`): `[a-b]` ranges expanded, `-` and
// missing cells the defaults.
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { MIDIMAP } from '../build/paths.ts'
import type { ControlState } from '../src/protocol'
import { control } from './controls'

const RANGE = /\[(\d+)-(\d+)\]/

// The `count` cells of a cell with a range, or the cell `count` times.
function expand(cell: string, count: number): string[] {
  const found = RANGE.exec(cell)
  if (!found) return Array.from({ length: count }, () => cell)
  return Array.from({ length: count }, (_, i) => cell.replace(RANGE, String(Number(found[1]) + i)))
}

function length(cells: string[]): number {
  const found = cells.map((cell) => RANGE.exec(cell)).find((range) => range)
  return found ? Number(found[2]) - Number(found[1]) + 1 : 1
}

function number(cell: string | undefined, empty: number): number {
  return !cell || cell === '-' ? empty : Number(cell)
}

function text(cell: string | undefined): string {
  return !cell || cell === '-' ? '' : cell
}

function parsed(cells: string[]): ControlState {
  const [name, kind, row, column, , , width, height, join, legend, icon, size] = cells
  const layout = { kind, row: Number(row), column: Number(column), width: number(width, 1), height: number(height, 1) }
  return control(name, { ...layout, join: text(join), legend: text(legend), icon: text(icon), size: number(size, 0) })
}

// The controls of `devices/<device>/profile.tsv`, in profile order.
export function profile(device: string): ControlState[] {
  const lines = readFileSync(resolve(MIDIMAP, 'devices', device, 'profile.tsv'), 'utf8')
    .trim()
    .split(/\r?\n/)
  return lines.slice(1).flatMap((line) => {
    const cells = line.split('\t')
    const count = length(cells)
    const columns = cells.map((cell) => expand(cell, count))
    return Array.from({ length: count }, (_, i) => parsed(columns.map((cells) => cells[i])))
  })
}
