// The fixture states of the shots that the fixture host does not reach: each variant rewrites the messages of the
// host before the panel gets them (`page.ts`). `fixture`: the messages as they are. `follow`: an auto group of six
// encoders in the third row, as Follow maps an operator. `empty`: a first start, the device not found yet, no map
// and no presets.
import { LINEAR } from '../../src/curves'
import { LAYOUT } from '../../src/dev/layout'
import { numberText } from '../../src/dev/text'
import type { ControlState, ToPage } from '../../src/protocol'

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

export const VARIANTS = { fixture: (message: ToPage) => message, follow, empty } satisfies Record<string, Variant>

export type VariantName = keyof typeof VARIANTS
