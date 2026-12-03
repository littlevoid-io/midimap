// What the page and the worker of the browser host pass each other: plain JSON data, as `postMessage` carries it. The
// Python side reads and writes the same shapes (`browser/bridge.py`, `browser/inputs.py`). Panel messages are those of
// `spec/protocol.json`, unchanged.
import type { Snapshot, ToHost, ToPage } from '../protocol.ts'
import type { Param } from './adapter.ts'
import type { Dragged } from './drags.ts'

// The toggles of midimap the app sets (TouchDesigner: pars of the `midimap` COMP).
export type Flag =
  | 'Active'
  | 'Autoreconnect'
  | 'Followselection'
  | 'Followclosegaps'
  | 'Dropinsequence'
  | 'Toggleonturn'
  | 'Changemarks'
  | 'Paneldriveinedit'
  | 'Panelhardwarepositions'
export type Flags = Record<Flag, boolean>

// The fields of the store the page keeps, as TouchDesigner saves its pars.
export interface Fields {
  page: number
  layer: number
  preset: string
  mode: Snapshot['mode']
}

// What the page keeps of the host: the map as tsv text (empty: a new map), the preset files by file name
// (`<name>.map.tsv`, `<name>.values.tsv`; `_live.*`: the live state), the fields.
export interface Stored {
  map: string
  files: Record<string, string>
  fields: Fields
}

// A param of an adapter with its value, as the host gets it. `action`: an action of the adapter (`Adapter.actions`), a
// pulse.
export interface Described extends Param {
  value: number
  action?: boolean
}

// MIDI in and out port names; both empty: the host finds the ports of the device by their names.
export type Ports = [string, string]

// `device`: `auto` (the host chooses by the port names of its first scan, `browser/bridge.py`), or a device of
// `midimap.zip`: shipped (`lcxl3`), of the app's device folders, or `generic`.
export interface Config {
  device: string
  relative: boolean
  ports: Ports
  flags: Flags
  stored: Stored
  params: Described[]
  active: string | null
}

// Start times of the worker in ms: Pyodide loaded and `midimap.zip` fetched, the bridge built (files unpacked and
// imported), the host loaded (map read, ports asked for), the sum from `start`.
export interface Times {
  runtime: number
  sources: number
  host: number
  total: number
}

// Page -> worker. `start` comes first; `base`: where `pyodide/` and `midimap.zip` are served. `bind`: targets bound to a
// control by a call of the app, as if dropped on it.
export type ToWorker =
  | { kind: 'start'; base: string; config: Config }
  | { kind: 'connect' }
  | { kind: 'panel'; message: ToHost }
  | { kind: 'midi'; message: number[]; time: number }
  | { kind: 'scanned'; id: number; inputs: string[]; outputs: string[]; note: string }
  | { kind: 'opened'; id: number; connected: boolean; note: string }
  | { kind: 'reconnect' }
  | { kind: 'params'; params: Described[] }
  | { kind: 'values'; values: Record<string, number> }
  | { kind: 'active'; owner: string | null }
  | { kind: 'drag'; items: Dragged | null }
  | { kind: 'point'; u: number; v: number }
  | { kind: 'drop'; items: Dragged; u: number; v: number }
  | { kind: 'bind'; targets: string[]; control: string }
  | { kind: 'act'; action: string }
  | { kind: 'history'; step: 'undo' | 'redo' }
  | { kind: 'flag'; name: Flag; value: boolean }
  | { kind: 'save' }

// Worker -> page. `page` goes to every page, `panel` to the page of the panel alone: one panel, both to it. `scan`: the
// names of the MIDI ports, answered by `scanned`; `open`: open the MIDI ports `ports` (in, out), answered by `opened`;
// both with the same `id`. `ports`: the ports open now. `reveal`: show the folders of these owners (the panel opened the
// params of a binding).
export type FromWorker =
  | { kind: 'ready'; times: Times }
  | { kind: 'page'; message: ToPage }
  | { kind: 'panel'; message: ToPage }
  | { kind: 'device'; messages: number[][] }
  | { kind: 'scan'; id: number }
  | { kind: 'open'; id: number; ports: Ports }
  | { kind: 'close' }
  | { kind: 'ports'; ports: Ports }
  | { kind: 'status'; status: string }
  | { kind: 'write'; values: Record<string, number> }
  | { kind: 'reveal'; owners: string[] }
  | { kind: 'stored'; map?: string; files?: Record<string, string | null>; fields?: Fields }
  | { kind: 'history'; undo: string | null; redo: string | null }
  | { kind: 'error'; message: string }

// Inputs the worker runtime adds for the Python side (`load` at start, `fire` a timer, `frame` the end of a frame),
// and the timers and frame ends it asks for. Every input carries `now`, the clock of the runtime in seconds.
export type Input =
  Exclude<ToWorker, { kind: 'start' }> | { kind: 'load' } | { kind: 'fire'; id: number } | { kind: 'frame' }
export type Output = FromWorker | { kind: 'later'; id: number; seconds: number } | { kind: 'frame' }

// One end of a channel: a `Worker`, the scope of a worker, or an end of a channel in one thread (tests).
export interface Endpoint<Sent, Received> {
  postMessage(message: Sent): void
  onmessage: ((event: MessageEvent<Received>) => void) | null
}
