// The second line of a cell: its value, or what a previewed edit does to it.
import type { Change, ControlState } from './protocol'

export type Line = { text: string; tone: 'value' | 'old' | 'note' | 'warning' }

// A replaced binding shows its label struck through; a binding moved here names the control it comes from. A value the
// last recall could not apply shows the warning of the host (`missing`).
export function lineOf(control: ControlState, change: Change | undefined, controls: ControlState[]): Line {
  if (change?.kind === 'replaced') return { text: control.label, tone: 'old' }
  if (change?.kind === 'moved') {
    const source = controls.find((other) => other.target === change.target && other !== control)
    return { text: source ? `from ${source.control}` : '', tone: 'note' }
  }
  if (control.warning) return { text: control.warning, tone: 'warning' }
  return { text: control.text, tone: 'value' }
}

// Classes of the second line by its tone.
export const LINE_TONES: Record<Line['tone'], string> = {
  value: 'font-mono text-ink-2',
  old: 'text-ink-3 line-through',
  note: 'text-ink-3',
  warning: 'text-warning',
}
// The name of a control: shown while the map shows names, on a cell wide enough for it. It does not shrink: a value
// beside it does.
export const NAME = 'hidden shrink-0 text-name text-ink-3 whitespace-nowrap in-[.names]:not-in-[.narrow]:block'
