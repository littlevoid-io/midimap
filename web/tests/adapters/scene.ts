// The little-dialkit panel the adapter tests run on (happy-dom stands in for the browser), and what they look up in it.
import { curve, Panel } from '@littlevoid/little-dialkit'
import { dialkitAdapter, type DialKitOptions } from '../../src/adapters/dialkit.ts'

const CONFIG = {
  radius: curve([12, 0, 100, 0.5], 'cubicIn'),
  glow: {
    samples: [16, 1, 64, 1] as [number, number, number, number],
    on: true,
    shape: { mode: { type: 'select' as const, options: ['box', { value: 'gauss', label: 'Gauss' }] } },
  },
  tint: '#ff8800',
  shake: { type: 'action' as const },
}

export type Config = typeof CONFIG

let panel: Panel<Config> | undefined

// A new panel in place of the one before, at its defaults: DialKit's store keeps the values of a panel id.
export function create(onAction = (action: string) => void action, options: DialKitOptions = {}) {
  panel?.destroy()
  localStorage.clear()
  const target = document.body.appendChild(document.createElement('div'))
  const created = new Panel('Scene', CONFIG, { id: 'scene', target, onAction })
  created.kit.resetValues()
  panel = created
  return { adapter: dialkitAdapter(created, options), panel: created, config: CONFIG }
}

export function rowOf(label: string): HTMLElement {
  const rows = [...document.querySelectorAll<HTMLElement>('.little-row')]
  return rows.find((row) => row.textContent?.includes(label)) as HTMLElement
}

// The overlay made last, and its tab.
export function overlay(): HTMLElement {
  return [...document.querySelectorAll<HTMLElement>('midimap-drag')].at(-1) as HTMLElement
}

export function tab(): HTMLElement {
  return overlay().shadowRoot?.querySelector('.tab') as HTMLElement
}

// True while the overlay draws the outline.
export function outlined(): boolean {
  return overlay().hasAttribute('data-active')
}

// The mark on an element: `grab`, `ghost`; null: none.
export function mark(element: Element): string | null {
  return element.getAttribute('data-midimap-drag')
}
