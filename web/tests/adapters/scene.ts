// The little-dialkit panel the adapter tests run on (happy-dom stands in for the browser), and what they look up in it.
import { curve, Panel } from '@littlevoid/little-dialkit'
import { dialkitAdapter } from '../../src/adapters/dialkit.ts'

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
export function create(onAction = (action: string) => void action) {
  panel?.destroy()
  localStorage.clear()
  const target = document.body.appendChild(document.createElement('div'))
  const created = new Panel('Scene', CONFIG, { id: 'scene', target, onAction })
  created.kit.resetValues()
  panel = created
  return { adapter: dialkitAdapter(created), panel: created, config: CONFIG }
}

export function rowOf(label: string): HTMLElement {
  const rows = [...document.querySelectorAll<HTMLElement>('.little-row')]
  return rows.find((row) => row.textContent?.includes(label)) as HTMLElement
}

// The drag handle shown last.
export function grip(): HTMLElement {
  return [...document.querySelectorAll<HTMLElement>('midimap-grip')].at(-1) as HTMLElement
}

// The outline on an element: `line`, `grab`; null: none.
export function mark(element: Element): string | null {
  return element.getAttribute('data-midimap-drag')
}
