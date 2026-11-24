// The page: start times, the benchmark report, target values and the feedback bytes of the frames.
import type { Frame } from './messages.ts'

// Feedback bytes kept on the page: the last messages sent.
const KEPT = 96

export function element<Type extends HTMLElement>(id: string): Type {
  const found = document.getElementById(id)
  if (found === null) throw new Error(`no element #${id}`)
  return found as Type
}

export function show(id: string, value: unknown): void {
  element(id).textContent = typeof value === 'string' ? value : JSON.stringify(value, rounded, 2)
}

function rounded(_key: string, value: unknown): unknown {
  return typeof value === 'number' ? Number(value.toFixed(4)) : value
}

export function ports(id: string, found: MIDIPort[]): void {
  const options = found.map((port) => new Option(port.name ?? port.id, port.id))
  element<HTMLSelectElement>(id).replaceChildren(new Option('none', ''), ...options)
}

// Every target written so far with its last value, and the last feedback bytes in hex.
export class Frames {
  private readonly values = new Map<string, number>()
  private feedback: number[] = []
  private bytes = 0

  add(frame: Frame): void {
    if (frame.feedback.length === 0 && Object.keys(frame.changes).length === 0) return
    for (const [target, value] of Object.entries(frame.changes)) this.values.set(target, value)
    this.feedback = [...this.feedback, ...frame.feedback].slice(-KEPT)
    this.bytes += frame.feedback.length
    const lines = [...this.values].map(([target, value]) => `${target} = ${value.toFixed(4)}`)
    show('values', lines.join('\n'))
    show('feedback', `${this.bytes} bytes sent; last ${KEPT}:\n${this.feedback.map(hex).join(' ')}`)
  }
}

function hex(byte: number): string {
  return byte.toString(16).padStart(2, '0')
}
