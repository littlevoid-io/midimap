// The images of the panel in the docs (`npm run screenshots`): one shot per file `docs/screenshots/<name>.png`. Each
// starts the page afresh in the fixture state of `variant` (`variants.ts`) and `query` (`?editdrive=0`,
// `?positions=0`, `?pages=<n>`, `?exposed=1`), then takes its steps. Steps: `host`, a message of the page to the
// fixture host; `click`, a click on the element of a selector. `area`: the whole page, or the box around the elements
// of the selectors. The panel has one theme: dark.
import type { ToHost } from '../../src/protocol.ts'
import type { VariantName } from './variants.ts'

export type Step = { host: ToHost } | { click: string }

export interface Shot {
  name: string
  variant: VariantName
  query: string
  steps: Step[]
  viewport: { width: number; height: number }
  scheme: 'dark' | 'light'
  area: 'page' | string[]
}

const VIEWPORT = { width: 960, height: 560 }
const STATE = { variant: 'fixture', query: '', viewport: VIEWPORT, scheme: 'dark', area: 'page' } as const

function selected(...controls: string[]): Step {
  return { host: { type: 'select', controls } }
}

function driven(control: string, value: number): Step {
  return { host: { type: 'drive', control, value } }
}

export const SHOTS: Shot[] = [
  // Edit mode, page 1 of 2 mapped: groups, pickup, a missing target.
  { ...STATE, name: 'edit', steps: [] },
  { ...STATE, name: 'perform', steps: [{ host: { type: 'switch', mode: 'perform' } }] },
  // The whole group `noise` selected: plate and tab bar.
  { ...STATE, name: 'group', steps: [selected('k1', 'k2', 'k3', 'k4')] },
  // One control of a group selected, its curve picker open from the control tab.
  { ...STATE, name: 'curve', steps: [selected('k1'), { click: '[aria-label="Curve of Amplitude"]' }] },
  // Values changed from the preset `intro`: change marks, the preset differs; the preset list open.
  {
    ...STATE,
    name: 'presets',
    steps: [driven('k1', 0.8), driven('k3', 0.75), driven('s3', 0.3), { click: '[aria-label="Recall a preset"]' }],
  },
  // The auto group of a followed operator, selected: blue, dashed edge.
  { ...STATE, name: 'follow', variant: 'follow', steps: [selected('k17', 'k18', 'k19', 'k20', 'k21', 'k22')] },
  // Soft takeover: `k2`, `s1` wait for pickup at their device positions, `s2` is picked up.
  { ...STATE, name: 'pickup', steps: [], area: ['[data-control="k1"]', '[data-control="s4"]'] },
  // No device yet, no map, no presets.
  { ...STATE, name: 'empty', variant: 'empty', steps: [] },
]
