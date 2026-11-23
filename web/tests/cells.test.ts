import { expect, test } from 'vitest'
import { lineOf } from '../src/cells'
import { tonesOf } from '../src/tones'
import { control } from './controls'

const HERE = control('k2', { target: 'a:Old', label: 'Old', text: '0.5' })
const THERE = control('k9', { target: 'a:New' })
const CHANGE = { control: 'k2', target: 'a:New', color: 'ff0000', auto: false }

test('a cell shows its value, the label it loses struck, or where its new binding comes from', () => {
  expect(lineOf(HERE, undefined, [HERE, THERE])).toEqual({ text: '0.5', tone: 'value' })
  expect(lineOf(HERE, { ...CHANGE, kind: 'replaced' }, [HERE, THERE])).toEqual({ text: 'Old', tone: 'old' })
  expect(lineOf(HERE, { ...CHANGE, kind: 'moved' }, [HERE, THERE])).toEqual({ text: 'from k9', tone: 'note' })
})

test('a cell with a recall warning shows it in place of its value; a previewed change goes first', () => {
  const missing = { ...HERE, warning: 'missing' }
  expect(lineOf(missing, undefined, [missing, THERE])).toEqual({ text: 'missing', tone: 'warning' })
  expect(lineOf(missing, { ...CHANGE, kind: 'replaced' }, [missing, THERE])).toEqual({ text: 'Old', tone: 'old' })
})

test('lit tones keep the lightness order of the LEDs; white stays grey', () => {
  const grey = tonesOf('ffffff').lit
  expect(grey.slice(1, 3)).toBe(grey.slice(3, 5))
  expect(grey.slice(3, 5)).toBe(grey.slice(5, 7))
  const brightness = (hex: string) =>
    parseInt(tonesOf(hex).lit.slice(3, 5), 16) + parseInt(tonesOf(hex).lit.slice(1, 3), 16)
  expect(brightness('ffff00')).toBeGreaterThan(brightness('0000ff'))
  expect(tonesOf('ff8000')).toBe(tonesOf('ff8000'))
})
