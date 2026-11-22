import { expect, test } from 'vitest'
import { GLYPHS, SYMBOLS } from '../src/glyphs'
import { ICONS, isIcon } from '../src/icons'

test('an icon is a name of the profile vocabulary, not any key of an object', () => {
  expect(isIcon('chevron-up')).toBe(true)
  expect(isIcon('toString')).toBe(false)
  expect(isIcon('')).toBe(false)
})

test('the font keeps one private-use glyph per icon and symbol', () => {
  const codes = [...GLYPHS].map((glyph) => glyph.codePointAt(0) ?? 0)
  expect(codes).toHaveLength(Object.keys(ICONS).length + Object.keys(SYMBOLS).length)
  expect(new Set(codes).size).toBe(codes.length)
  expect(codes.every((code) => code >= 0xe000 && code <= 0xf8ff)).toBe(true)
})
