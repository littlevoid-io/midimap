// The screen wake lock (`wake.ts`) on stand-ins for the document and the navigator: a request while visible, again
// each time the page shows, none while hidden, none without the API, and a refusal that stays quiet.
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import { keepAwake } from '../src/wake'

let listeners: (() => void)[] = []
let page = {
  visibilityState: 'visible',
  addEventListener: (_type: string, listener: () => void) => listeners.push(listener),
}
const request = vi.fn(() => Promise.resolve({}))

beforeEach(() => {
  listeners = []
  page = { ...page, visibilityState: 'visible' }
  request.mockClear()
  vi.stubGlobal('document', page)
  vi.stubGlobal('navigator', { wakeLock: { request } })
})

afterEach(() => vi.unstubAllGlobals())

// The page becomes `state` and says so.
function show(state: string): void {
  page.visibilityState = state
  for (const listener of listeners) listener()
}

test('a visible page requests the screen lock', () => {
  keepAwake()
  expect(request.mock.calls).toEqual([['screen']])
})

test('the lock is requested again when the page shows, not when it hides', () => {
  keepAwake()
  show('hidden')
  expect(request).toHaveBeenCalledTimes(1)
  show('visible')
  expect(request).toHaveBeenCalledTimes(2)
})

test('a page that starts hidden requests the lock once it shows', () => {
  page.visibilityState = 'hidden'
  keepAwake()
  expect(request).not.toHaveBeenCalled()
  show('visible')
  expect(request).toHaveBeenCalledTimes(1)
})

test('without the API nothing is requested or listened to', () => {
  vi.stubGlobal('navigator', {})
  keepAwake()
  expect(listeners).toEqual([])
})

test('a refused request raises nothing', async () => {
  request.mockImplementationOnce(() => Promise.reject(new Error('refused')))
  keepAwake()
  await Promise.resolve()
  expect(request).toHaveBeenCalledTimes(1)
})
