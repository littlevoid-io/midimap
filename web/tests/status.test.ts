import { expect, test } from 'vitest'
import { tone } from '../src/status'

test.each([
  ['', 'off'],
  ['off', 'off'],
  ['ready', 'ready'],
  ['ready, another host uses the device', 'ready'],
  ['waiting for the device', 'busy'],
  ['reconnecting', 'busy'],
  ['device not connected', 'error'],
  ['no answer from the device', 'error'],
  ['device left host mode', 'error'],
])('the status %j has the tone %s', (status, expected) => {
  expect(tone(status)).toBe(expected)
})
