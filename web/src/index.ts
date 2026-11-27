// The package `@littlevoid/midimap`: the browser host (`createMidimap`), the panel (`mountPanel`), the adapter contract
// and the transport. Adapters of panel libraries: `@littlevoid/midimap/dialkit`, `@littlevoid/midimap/lil-gui`,
// `@littlevoid/midimap/tweakpane`; the Vite plugin: `@littlevoid/midimap/vite`; a fake device:
// `@littlevoid/midimap/testing`.
export { AUTOMATIC, createMidimap, FLAGS } from './host/midimap.ts'
export type { Midimap, MidimapEvents, MidimapOptions } from './host/midimap.ts'
export type { Fields, Flag, Flags, Ports, Stored, Times } from './host/messages.ts'
export type { StoredView } from './host/store.ts'
export type { Action, Adapter, Change, Param, Style } from './host/adapter.ts'
export { ObjectAdapter, type Field } from './host/objects.ts'
export { dragged, endDrag, startDrag, type Dragged } from './host/drags.ts'
export { mountPanel } from './panel.ts'
export type { Panel, PanelOptions, ToHost, ToPage, Transport, TransportEvents } from './panel.ts'
