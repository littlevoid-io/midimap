// The controls of the fixture host: the Launch Control XL 3 as `devices/lcxl3/profile.tsv` lays it out, some of them bound.
import actions from '../../../spec/actions.json'
import type { ControlState } from '../protocol'

type Layout = Pick<ControlState, 'kind' | 'row' | 'column'> & Partial<ControlState>
export type Binding = Pick<ControlState, 'label' | 'type'> & Partial<ControlState>

function control(name: string, layout: Layout): ControlState {
  const place = { width: 1, height: 1, join: '', legend: '', icon: '', size: 0 }
  const binding = { target: '', label: '', text: '', position: null, color: null, group: '', auto: false, layer: 1 }
  const light = { pinned: false, curve: '', type: '', steps: 0, index: null, origin: null }
  const device = { physical: null, pickup: false, changed: false, warning: '' }
  return { control: name, ...place, ...binding, ...light, ...device, ...layout }
}

function row(prefix: string, first: number, kind: string, row: number, extra: Partial<ControlState> = {}) {
  return Array.from({ length: 8 }, (_, i) => control(`${prefix}${first + i}`, { kind, row, column: 3 + i, ...extra }))
}

export const LAYOUT: ControlState[] = [
  control('display', { kind: 'display', row: 1, column: 1, width: 2 }),
  control('pageup', { kind: 'button', row: 2, column: 1, join: 'page', legend: 'Page', icon: 'chevron-up' }),
  control('pagedown', { kind: 'button', row: 2, column: 2, join: 'page', icon: 'chevron-down' }),
  control('trackleft', { kind: 'button', row: 3, column: 1, join: 'track', legend: 'Track', icon: 'chevron-left' }),
  control('trackright', { kind: 'button', row: 3, column: 2, join: 'track', icon: 'chevron-right' }),
  control('record', { kind: 'button', row: 4, column: 1, width: 2, join: 'transport', icon: 'circle' }),
  control('play', { kind: 'button', row: 5, column: 1, width: 2, join: 'transport', icon: 'play' }),
  control('shift', { kind: 'button', row: 6, column: 1, width: 2, legend: 'Shift' }),
  control('mode', { kind: 'fixed', row: 7, column: 1, width: 2, legend: 'Mode' }),
  ...row('k', 1, 'encoder', 1),
  ...row('k', 9, 'encoder', 2),
  ...row('k', 17, 'encoder', 3),
  ...row('s', 1, 'fader', 4, { height: 4 }),
  ...row('b', 1, 'button', 8, { join: 'row8' }),
  ...row('b', 9, 'button', 9, { join: 'row9' }),
]

const NOISE = { group: 'noise', color: 'ff8000', type: 'float' }
// A group at the right edge in two rows: a control tab there goes left of the group tab.
const GRAIN = { group: 'grain', color: '8000ff', type: 'float' }
// A group in three islands: one in the top row, one at the left of row 2, a button below the faders.
const TRAIL = { group: 'trail', color: '40c0c0' }
// The hold of the fixture: Shift Layer, as the default of the profile.
export const HOLD = 'layer.shift'
// The bindings of the fixture by control; `k11` lost its target at the last recall. `k2` and `s1` wait for pickup at
// their device position (`physical`), `s2` is picked up. Curves: linear unless given (`answers.ts`).
export const BINDINGS: Record<string, Binding> = {
  k1: { label: 'Amplitude', ...NOISE, curve: 'Quadratic.Out' },
  k2: { label: 'Period', ...NOISE, physical: 0.85, pickup: true },
  k3: { label: 'Harmonics', ...NOISE, type: 'int', steps: 5 },
  k4: { label: 'Type', ...NOISE, type: 'menu', steps: 4 },
  k6: { label: 'Blend', ...TRAIL, type: 'menu', steps: 3 },
  k7: { label: 'Grain', ...GRAIN },
  k8: { label: 'Spread', ...GRAIN, curve: 'Cubic.InOut' },
  k9: { label: 'Shape', ...TRAIL, type: 'menu', steps: 4 },
  k15: { label: 'Density', ...GRAIN },
  k16: { label: 'Jitter', ...GRAIN },
  k11: { label: 'Gain', type: 'float', color: '00a0ff', warning: 'missing', curve: 'Sinusoidal.InOut' },
  s1: { label: 'Opacity', type: 'float', color: '40d070', physical: 0.2, pickup: true, curve: 'Exponential.In' },
  s2: { label: 'Offset', type: 'float', color: '40d070', origin: 0.5, physical: 0.5 },
  s3: { label: 'Steps', type: 'int', steps: 12, color: '40d070' },
  b1: { label: 'Bypass', type: 'toggle', color: 'ff4060' },
  b2: { label: 'Flash', type: 'momentary', color: 'ff4060' },
  b3: { label: 'Reset', type: 'pulse', color: 'ff4060' },
  b11: { label: 'Visible', ...TRAIL, type: 'toggle' },
  shift: { label: actions.holds[HOLD], type: 'action', target: HOLD, color: 'ffffff' },
}

// A Shift binding of the fixture to `target`, labeled as the host labels the action.
function shiftBinding(target: keyof typeof actions.actions): Binding {
  return { label: actions.actions[target], type: 'action', target, layer: 0, color: 'ffffff' }
}

// The Shift bindings of the fixture, live while Shift Layer is held (layer 0), as the defaults of the profile.
export const SHIFTS: Record<string, Binding> = {
  pageup: shiftBinding('page.first'),
  pagedown: shiftBinding('page.last'),
  trackleft: shiftBinding('layer.previous'),
  trackright: shiftBinding('layer.next'),
}
