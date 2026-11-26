// The tone of the status dot, from the status text of the host (`core/connection.py`): the text starts with the
// status of the device; a note of another host may follow it.
export type Tone = 'ready' | 'busy' | 'off' | 'error'

const READY = 'ready'
const OFF = 'off'
const BUSY = ['waiting for the device', 'reconnecting']

// No status (no host yet) and `off` are disabled; every other text that is not ready or on its way is an error.
export function tone(status: string): Tone {
  if (!status || status === OFF) return 'off'
  if (status.startsWith(READY)) return 'ready'
  return BUSY.some((text) => status.startsWith(text)) ? 'busy' : 'error'
}
