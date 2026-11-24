// The device of the fixture host: `device('<control>', <position>)` in the console moves a control there, a button 1
// pressed and 0 released (`fixture.ts`). The host keeps the position of each control whatever its binding, as the
// `physical` of `state`.
import type { Snapshot } from '../protocol'

const positions = new Map<string, number>()

export function move(control: string, position: number): void {
  positions.set(control, position)
}

// `snapshot` with the positions of the controls moved at the device.
export function placed(snapshot: Snapshot): Snapshot {
  const controls = snapshot.controls.map((control) => ({
    ...control,
    physical: positions.get(control.control) ?? control.physical,
  }))
  return { ...snapshot, controls }
}
