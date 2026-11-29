// The images of the panel in the docs (`npm run screenshots`): one shot per file `docs/screenshots/<name>.png`. Each
// starts the page afresh in the fixture state of `variant` (`variants.ts`) and `query` (`?editdrive=0`,
// `?positions=0`, `?pages=<n>`, `?exposed=1`), then takes its steps. Steps: `host`, a message of the page to the
// fixture host; `click`, `menu`: a click, a right click on the element of a selector, then the pointer rests in the
// header; `hover`: the pointer moves onto the element and stays (a submenu opens); `wait`: until an element of the
// selector is in the page. `area`: the whole page, or the box
// around the elements of the selectors. The panel has one theme: dark.
import type { ToHost } from '../../src/protocol.ts'
import type { VariantName } from './variants.ts'

export type Step = { host: ToHost } | { click: string } | { menu: string } | { hover: string } | { wait: string }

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

// The whole group `noise` selected: plate and tab bar.
const GROUP: Shot = { ...STATE, name: 'group', steps: [selected('k1', 'k2', 'k3', 'k4')] }

export const SHOTS: Shot[] = [
  // Edit mode, page 1 of 2 mapped: groups, pickup, a missing target.
  { ...STATE, name: 'edit', steps: [] },
  { ...STATE, name: 'perform', steps: [{ host: { type: 'switch', mode: 'perform' } }] },
  GROUP,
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
  // The button rows: `b4`, `b6` bound to actions, `b5` to a flagged pulse of `strobe1`, beside parameters.
  { ...STATE, name: 'actions', variant: 'actions', steps: [], area: ['[data-control="b1"]', '[data-control="b16"]'] },
  // The menu of `b5` (right click): the actions by source, the submenu of the action owner `strobe1` open over the
  // unbound buttons.
  {
    ...STATE,
    name: 'action-menu',
    variant: 'actions',
    steps: [{ menu: '[data-control="b5"]' }, { hover: '[role="menuitem"]:has-text("strobe1")' }],
  },
]

// The frames of `hosts.html`, each with the panel at its own viewport.
export type Frame = 'editor' | 'browser' | 'phone'

export interface Composition {
  name: string
  shot: Shot
  viewport: Shot['viewport']
  frames: Record<Frame, Shot['viewport']>
}

// The image at the top of the README (`hosts.ts`): the state of `group` taken at the viewport of each frame, placed
// in a drawn node editor (a floating panel window), a desktop browser and a phone in landscape, stacked on one canvas:
// each frame covers 40% of the width of the one behind it and sits lower. The browser's address field shows a LAN
// address. The phone panel is taken at the landscape viewport of a 6.3 inch phone, 874 x 402, less the 59 points the
// camera island keeps free on the left (`.screen img` of `devices.css`).
export const HOSTS: Composition = {
  name: 'hosts',
  shot: GROUP,
  viewport: { width: 1200, height: 600 },
  frames: {
    editor: { width: 760, height: 560 },
    browser: { width: 880, height: 620 },
    phone: { width: 815, height: 402 },
  },
}
