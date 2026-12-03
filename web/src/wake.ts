// Keeps the screen of the device on while the page is visible (Screen Wake Lock API). The browser drops the lock when
// the page is hidden, so it is requested again each time the page shows. Browsers offer the API only in a secure
// context (https, localhost); without it nothing happens. A refused request (battery saver) is left at that.

function request(): void {
  if (document.visibilityState !== 'visible') return
  navigator.wakeLock.request('screen').catch(() => undefined)
}

export function keepAwake(): void {
  if (!('wakeLock' in navigator)) return
  document.addEventListener('visibilitychange', request)
  request()
}
