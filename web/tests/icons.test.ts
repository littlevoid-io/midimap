import { expect, test } from 'vitest'
import { GLYPHS, SYMBOLS } from '../src/glyphs'
import { ICONS, isIcon } from '../src/icons'

test('an icon is a name of the profile vocabulary, not any key of an object', () => {
  expect(isIcon('chevron-up')).toBe(true)
  expect(isIcon('toString')).toBe(false)
  expect(isIcon('')).toBe(false)
})

// The private use areas of the font: the basic one and the supplementary one (Plane 15) of newer symbols.
function privateUse(code: number): boolean {
  return (code >= 0xe000 && code <= 0xf8ff) || (code >= 0xf0000 && code <= 0xffffd)
}

test('the font keeps the private-use glyph of every icon and symbol once', () => {
  const codes = [...GLYPHS].map((glyph) => glyph.codePointAt(0) ?? 0)
  const icons = Object.values(ICONS).map((icon) => icon.glyph.codePointAt(0) ?? 0)
  const kept = new Set([...icons, ...Object.values(SYMBOLS)])
  expect(codes).toHaveLength(kept.size)
  expect(new Set(codes)).toEqual(kept)
  expect(codes.every(privateUse)).toBe(true)
})
