import { expect, test } from 'vitest'
import {
  CHOICES,
  common,
  CURVE_CELL,
  curveInCell,
  curveName,
  curvePath,
  curveTone,
  LINEAR,
  shaped,
} from '../src/curves'
import { EASINGS } from '../src/easing'
import { control } from './controls'

const FLOAT = control('k1', { target: 'a:X', type: 'float', curve: 'Cubic.In' })
const MENU = control('k2', { target: 'a:Shape', type: 'menu', curve: LINEAR })
const TOGGLE = control('b1', { target: 'a:On', type: 'toggle', curve: LINEAR })
const ACTION = control('b2', { target: 'page.next', type: 'action' })

function points(path: string): number[][] {
  return path
    .slice(1)
    .split('L')
    .map((point) => point.split(' ').map(Number))
}

test('the picker has the variants of each family down, family after family', () => {
  expect(CHOICES.slice(0, 5)).toEqual([
    'Quadratic.In',
    'Quadratic.Out',
    'Quadratic.InOut',
    'Quadratic.OutIn',
    'Cubic.In',
  ])
  expect(CHOICES).toHaveLength(28)
  expect(CHOICES.every((choice) => choice in EASINGS)).toBe(true)
  expect(CHOICES.some((choice) => /Back|Elastic|Bounce/.test(choice))).toBe(false)
})

test('a curve is a path of 32 lines from the bottom left to the top right', () => {
  const linear = points(curvePath(LINEAR))
  expect(linear).toHaveLength(33)
  expect([linear[0], linear[16], linear[32]]).toEqual([
    [3, 21],
    [12, 12],
    [21, 3],
  ])
  expect(points(curvePath('Quadratic.In'))[16]).toEqual([12, 16.5])
})

test('a curve that leaves 0..1 is scaled into the box', () => {
  const values = points(curvePath('Elastic.Out')).map(([, y]) => y)
  expect(Math.min(...values)).toBeCloseTo(3)
  expect(Math.max(...values)).toBeLessThanOrEqual(21)
})

test('a curve shapes floats, ints and menus; the bindings of a selection share one or differ', () => {
  expect([FLOAT, MENU, TOGGLE, ACTION, control('k9')].map(shaped)).toEqual([true, true, false, false, false])
  expect(shaped({ ...FLOAT, kind: 'fader' })).toBe(true)
  expect(shaped({ ...FLOAT, kind: 'button' })).toBe(false)
  expect(common([FLOAT, { ...MENU, curve: 'Cubic.In' }])).toBe('Cubic.In')
  expect(common([FLOAT, MENU])).toBeNull()
})

test('a cell as wide as CURVE_CELL or wider shows the curve of its binding', () => {
  expect([curveInCell(FLOAT, CURVE_CELL), curveInCell(FLOAT, CURVE_CELL - 1)]).toEqual([true, false])
  expect([curveInCell(ACTION, CURVE_CELL), curveInCell(control('k9'), CURVE_CELL)]).toEqual([false, false])
})

test('a curve that is not linear is accented; a muted linear one is dimmed', () => {
  expect([curveTone('Cubic.In'), curveTone(LINEAR), curveTone(LINEAR, true)]).toEqual(['text-accent', '', 'text-ink-4'])
})

test('curves are named for people', () => {
  expect([curveName(LINEAR), curveName('Cubic.InOut'), curveName(null)]).toEqual(['Linear', 'Cubic InOut', 'Mixed'])
})
