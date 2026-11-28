// The fixture states of the shots that the fixture host does not reach: each variant rewrites the messages of the
// host before the panel gets them (`page.ts`). `fixture`: the messages as they are. `follow`: an auto group of six
// encoders in the third row, as Follow maps an operator. `empty`: a first start, the device not found yet, no map
// and no presets. `actions`: the actions a button can take as the host lists them, with the flagged pulses of an
// action owner, and three buttons bound to actions. `ready`: the device status `ready`, for the layout shots
// (`layouts.ts`), whose host has no MIDI port.
import actions from '../../../spec/actions.json'
import { LINEAR } from '../../src/curves'
import { LAYOUT } from '../../src/dev/layout'
import { numberText } from '../../src/dev/text'
import type { Assignable, ControlState, Snapshot, ToPage } from '../../src/protocol'

type Variant = (message: ToPage) => ToPage

// The color of the auto group (`AUTO_COLOR` of `core/params.py`).
const AUTO_COLOR = '0050ff'
const OPERATOR = 'noise1'
// The pars of the followed operator by control, at their positions.
const FOLLOWED: Record<string, [label: string, position: number]> = {
  k17: ['Seed', 0.3],
  k18: ['Period', 0.62],
  k19: ['Harmonics', 0.45],
  k20: ['Spread', 0.8],
  k21: ['Gain', 0.55],
  k22: ['Roughness', 0.2],
}

function followed(control: ControlState): ControlState {
  const par = FOLLOWED[control.control]
  if (!par) return control
  const [label, position] = par
  const binding = { target: `${OPERATOR}:${label}`, label, type: 'float', curve: LINEAR, color: AUTO_COLOR }
  return { ...control, ...binding, group: OPERATOR, auto: true, position, text: numberText(position) }
}

const follow: Variant = (message) =>
  message.type === 'state' ? { ...message, controls: message.controls.map(followed) } : message

const empty: Variant = (message) => {
  if (message.type === 'bindings') return { ...message, bindings: [] }
  if (message.type !== 'state') return message
  const unmapped = { controls: LAYOUT, page: 1, pages: 1, presets: [], preset: '', differs: false }
  return { ...message, ...unmapped, status: 'waiting for the device' }
}

// An operator in `Actionowners` and its pulses, flagged as actions; their source is the operator name.
const OWNER = 'strobe1'
const PULSES = ['Strobe', 'Restart', 'Randomize']
// The sources of the built-in actions by the first part of their target, in the order of the menu.
const SECTIONS: Record<string, string> = { page: 'Pages', layer: 'Layers', preset: 'Presets' }
const ORDER = Object.values(SECTIONS)
// The buttons bound to actions; a flagged pulse binds as a pulse of its operator. No color: white (`MANUAL_COLOR`).
const ACTION_BINDINGS: Record<string, Partial<ControlState>> = {
  b4: { target: 'page.next', label: actions.actions['page.next'], type: 'action' },
  b5: { target: `${OWNER}:Restart`, label: 'Restart', type: 'pulse' },
  b6: { target: 'preset.next', label: actions.actions['preset.next'], type: 'action' },
}

// The actions of the menu of a button, as `available` of `core/actions.py` lists them: the built-in ones by source
// (a hold of each layer up to one past the last, a recall of each preset), then the pulses of the owner.
function actionsOf({ layers, presets }: Snapshot): Assignable[] {
  const holds = Array.from({ length: layers + 1 }, (_, i) => [`layer.${i + 1}`, `Hold layer ${i + 1}`])
  const recalls = presets.map((name) => [`preset.${name}`, name])
  const built = [...Object.entries(actions.actions), ...Object.entries(actions.holds), ...holds, ...recalls]
  const listed = built.map(([target, label]) => ({ target, label, source: SECTIONS[target.split('.')[0]] }))
  const sorted = listed.sort((first, second) => ORDER.indexOf(first.source) - ORDER.indexOf(second.source))
  return [...sorted, ...PULSES.map((pulse) => ({ target: `${OWNER}:${pulse}`, label: pulse, source: OWNER }))]
}

function actionBound(control: ControlState): ControlState {
  const binding = ACTION_BINDINGS[control.control]
  return binding ? { ...control, ...binding, color: 'ffffff', curve: '', text: '', position: null } : control
}

const withActions: Variant = (message) =>
  message.type === 'state'
    ? { ...message, actions: actionsOf(message), controls: message.controls.map(actionBound) }
    : message

const ready: Variant = (message) => (message.type === 'state' ? { ...message, status: 'ready' } : message)

export const VARIANTS = {
  fixture: (message: ToPage) => message,
  follow,
  empty,
  actions: withActions,
  ready,
} satisfies Record<string, Variant>

export type VariantName = keyof typeof VARIANTS
