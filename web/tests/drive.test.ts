// The `drive` messages of the page: moves once per frame, the last value of each control winning; presses at once.
import { beforeEach, expect, test, vi } from 'vitest'
import { send } from '../src/state/host'
import { drive, driveAtOnce } from '../src/state/drive'

vi.mock('../src/state/host', () => ({ send: vi.fn() }))
const frames: FrameRequestCallback[] = []
vi.stubGlobal('requestAnimationFrame', (callback: FrameRequestCallback) => frames.push(callback))

function nextFrame(): void {
  frames.splice(0).forEach((callback) => callback(0))
}

beforeEach(() => {
  nextFrame()
  vi.mocked(send).mockClear()
})

test('moves wait for the next frame; the last value of each control is sent once', () => {
  drive('s1', 0.2)
  drive('s1', 0.3)
  drive('k1', 0.9)
  expect(send).not.toHaveBeenCalled()
  nextFrame()
  expect(vi.mocked(send).mock.calls).toEqual([
    [{ type: 'drive', control: 's1', value: 0.3 }],
    [{ type: 'drive', control: 'k1', value: 0.9 }],
  ])
})

test('one frame is asked for however many moves come before it', () => {
  drive('s1', 0.2)
  drive('s2', 0.4)
  expect(frames).toHaveLength(1)
})

test('a press is sent at once and drops a move of its control still queued', () => {
  drive('b1', 0.5)
  driveAtOnce('b1', 1)
  expect(send).toHaveBeenCalledWith({ type: 'drive', control: 'b1', value: 1 })
  nextFrame()
  expect(send).toHaveBeenCalledTimes(1)
})
