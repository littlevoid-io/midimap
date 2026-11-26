// A press on a pulse in the panel of a library (a function of lil-gui, an action of DialKit, an action of the adapter)
// holds it until the press ends: its adapter reads it as 1 meanwhile (`Tracker.hold`), so the light of a control bound to it shows the press as
// a press of the control does. A press with Alt drags (`rows.ts`): it holds nothing.
import type { Rows } from './rows.ts'
import type { Tracker } from './tracker.ts'

type Holder = Pick<Tracker, 'hold'>

function press(event: PointerEvent, rows: Rows, tracker: Holder): void {
  if (event.altKey || !(event.target instanceof Element)) return
  const targets = rows.row(event.target)?.targets ?? []
  const [target] = targets
  if (targets.length !== 1 || target === undefined) return
  const action = rows.actions?.().some((found) => found.id === target)
  if (action || rows.params().find((param) => param.id === target)?.style === 'pulse') tracker.hold(target)
}

export function holdPresses(root: HTMLElement, rows: Rows, tracker: Holder, signal: AbortSignal): void {
  root.addEventListener('pointerdown', (event) => press(event, rows, tracker), { capture: true, signal })
  for (const kind of ['pointerup', 'pointercancel', 'blur'])
    window.addEventListener(kind, () => tracker.hold(null), { capture: true, signal })
}
