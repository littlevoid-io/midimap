// The welcome of the host: the page applies the messages of a host of its own protocol version only.
import { beforeEach, expect, test } from 'vitest'
import { protocolVersion } from '../../spec/protocol.json'
import type { Snapshot } from '../src/protocol'
import { closed, forget, receive } from '../src/state/messages'
import { snapshot } from '../src/state/panel'
import { mismatched } from '../src/state/version'

const STATE: Snapshot = {
  type: 'state',
  controls: [],
  page: 1,
  pages: 1,
  selected: [],
  status: 'ready',
  device: 'Launch Control XL 3',
  mode: 'edit',
  editDrive: true,
  positions: true,
  exposed: true,
  draft: false,
  presets: [],
  preset: '',
  differs: false,
  note: '',
  layer: 1,
  layers: 1,
  actions: [],
  shifts: {},
}

beforeEach(() => forget())

test('a state before the welcome is not applied', () => {
  receive(STATE)
  expect([snapshot.value, mismatched.value]).toEqual([null, false])
})

test('after a welcome of this version the state is applied', () => {
  receive({ type: 'welcome', protocolVersion })
  receive(STATE)
  expect([snapshot.value?.exposed, mismatched.value]).toEqual([true, false])
})

test('a welcome of another version is a mismatch that drops the state of the host before', () => {
  receive({ type: 'welcome', protocolVersion })
  receive(STATE)
  receive({ type: 'welcome', protocolVersion: protocolVersion + 1 })
  receive(STATE)
  expect([snapshot.value, mismatched.value]).toEqual([null, true])
})

test('a closed host waits for the next welcome', () => {
  receive({ type: 'welcome', protocolVersion: protocolVersion + 1 })
  closed('gone')
  expect(mismatched.value).toBe(false)
  receive(STATE)
  expect(snapshot.value).toBeNull()
})
