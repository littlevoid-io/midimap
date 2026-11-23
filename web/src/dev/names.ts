// Preset names of the fixture host, as in `core/names.py` (`docs/presets.md`, Naming): the order of the list, the
// first free `preset01` and the name of a duplicate. Case is ignored, as by the file system. Numbers are BigInts:
// a suffix of any length counts up exactly.

const NEW = 'preset'
const WIDTH = 2
const SUFFIX = /[0-9]+$/

function compare(first: string, second: string): number {
  return first < second ? -1 : first > second ? 1 : 0
}

// Plain order of the characters, case ignored (no natural sort).
export function byName(first: string, second: string): number {
  return compare(first.toLowerCase(), second.toLowerCase()) || compare(first, second)
}

function padded(stem: string, number: bigint, width: number): string {
  return `${stem}${String(number).padStart(width, '0')}`
}

// `<stem><number>` zero-padded to `width` digits, from `number` up to the first that `names` do not hold.
export function numberedName(stem: string, number: bigint, width: number, names: Iterable<string>): string {
  const taken = new Set(Array.from(names, (name) => name.toLowerCase()))
  while (taken.has(padded(stem, number, width).toLowerCase())) number += 1n
  return padded(stem, number, width)
}

export function freeName(names: Iterable<string>): string {
  return numberedName(NEW, 1n, WIDTH, names)
}

// The numeric suffix counted up, as wide as the source's; without one `<name> 02`.
export function copyName(name: string, names: Iterable<string>): string {
  const suffix = SUFFIX.exec(name)
  if (!suffix) return numberedName(`${name} `, 2n, WIDTH, names)
  return numberedName(name.slice(0, suffix.index), BigInt(suffix[0]) + 1n, suffix[0].length, names)
}
