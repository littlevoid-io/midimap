// Preset names of the fixture host match the host's: the cases of the vectors.
import { expect, test } from 'vitest'
import presetNames from '../../spec/vectors/presetNames.json'
import { byName, copyName, freeName } from '../src/dev/names'

const cases = presetNames as { free?: string[]; copy?: string; names?: string[]; name?: string }[]

test.each(cases.filter((item) => item.free))('the first free name beside $free', ({ free, name }) => {
  expect(freeName(free ?? [])).toBe(name)
})

test.each(cases.filter((item) => item.copy))('a duplicate of $copy', ({ copy, names, name }) => {
  expect(copyName(copy ?? '', names ?? [])).toBe(name)
})

test('names sort by their characters, case ignored', () => {
  expect(['preset2', 'b', 'preset10', 'Preset01', 'Alpha'].sort(byName)).toEqual([
    'Alpha',
    'b',
    'Preset01',
    'preset10',
    'preset2',
  ])
})
