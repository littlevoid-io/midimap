// The controls of the fake XL3 in the demo: a few encoders and faders as sliders, page and button presses, and the
// messages the host sent the device, in hex. An encoder position the host sends moves its slider, as on the device.
import type { FakeXl3 } from '../xl3.ts'

const ANALOG = 0xbf
const BUTTONS = 0xb0
// Sliders: name, controller number (`devices/lcxl3/profile.tsv`).
const SLIDERS: [string, number][] = [
  ['k1', 13],
  ['k2', 14],
  ['k3', 15],
  ['k4', 16],
  ['s1', 5],
  ['s2', 6],
]
const PRESSES: [string, number][] = [
  ['Page up', 106],
  ['Page down', 107],
  ['b1', 37],
  ['b2', 38],
]
// Messages kept in the log.
const KEPT = 24

function hex(message: number[]): string {
  return message.map((byte) => byte.toString(16).padStart(2, '0')).join(' ')
}

function slider(xl3: FakeXl3, name: string, number: number): HTMLElement {
  const row = document.createElement('label')
  row.className = 'row'
  const input = Object.assign(document.createElement('input'), { type: 'range', min: '0', max: '127', value: '0' })
  input.dataset.number = String(number)
  input.addEventListener('input', () => xl3.move(ANALOG, number, Number(input.value)))
  row.append(name, input, document.createElement('span'))
  return row
}

function press(xl3: FakeXl3, name: string, number: number): HTMLElement {
  const button = Object.assign(document.createElement('button'), { type: 'button', textContent: name })
  button.addEventListener('pointerdown', () => xl3.move(BUTTONS, number, 127))
  button.addEventListener('pointerup', () => xl3.move(BUTTONS, number, 0))
  return button
}

export function showDevice(xl3: FakeXl3, controls: HTMLElement, log: HTMLElement): void {
  controls.append(...SLIDERS.map(([name, number]) => slider(xl3, name, number)))
  controls.append(...PRESSES.map(([name, number]) => press(xl3, name, number)))
  const lines: string[] = []
  let count = 0
  xl3.listen = (message) => {
    count++
    lines.push(hex(message))
    lines.splice(0, Math.max(0, lines.length - KEPT))
    log.textContent = `${count} messages sent to the device; the last ${lines.length}:\n${lines.join('\n')}`
    const moved = message[0] === ANALOG && controls.querySelector<HTMLInputElement>(`[data-number="${message[1]}"]`)
    if (moved) moved.value = String(message[2])
  }
}
