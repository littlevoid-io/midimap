// Web MIDI with SysEx: lists the ports, feeds the chosen input to the mapper, sends the feedback to the chosen output.
// Nothing opens before the user picks a port: an input opens when it gets a handler, an output on the first send.
import type { Port } from './ports.ts'

export class Midi {
  private access: MIDIAccess | null = null
  private input: MIDIInput | null = null
  private output: MIDIOutput | null = null

  // Asks for MIDI with SysEx (a permission prompt); lists the ports, opens none.
  async connect(): Promise<void> {
    this.access = await navigator.requestMIDIAccess({ sysex: true })
  }

  inputs(): MIDIInput[] {
    return [...(this.access?.inputs.values() ?? [])]
  }

  outputs(): MIDIOutput[] {
    return [...(this.access?.outputs.values() ?? [])]
  }

  // Feeds the input of `id` (empty: none) to `port`.
  listen(id: string, port: Port): void {
    if (this.input !== null) this.input.onmidimessage = null
    this.input = this.access?.inputs.get(id) ?? null
    if (this.input === null) return
    this.input.onmidimessage = (event: MIDIMessageEvent) => {
      if (event.data !== null) port.send(Array.from(event.data))
    }
  }

  // The output of `id` (empty: none) gets `start` at once, then each frame's feedback (`send`).
  choose(id: string, start: number[]): void {
    this.output = this.access?.outputs.get(id) ?? null
    this.send(start)
  }

  send(bytes: number[]): void {
    if (this.output !== null && bytes.length > 0) this.output.send(bytes)
  }
}
