// `embed.html`: the panel embedded in a host page with styles of its own and a text field, with the fixture host.
// The log shows the keys the host page gets; the panel must not act on those typed in the host field. A second mount
// fails while one is mounted.
import { mountPanel, type Panel } from '../panel'
import { FixtureTransport } from './fixture'

const element = document.getElementById('panel') as HTMLElement
const log = document.getElementById('log') as HTMLElement
const toggle = document.getElementById('toggle') as HTMLButtonElement
let panel: Panel | null = mountPanel(element, new FixtureTransport())

function switched(): void {
  panel?.unmount()
  panel = panel ? null : mountPanel(element, new FixtureTransport())
  toggle.textContent = panel ? 'Unmount' : 'Mount'
}

function again(): void {
  try {
    mountPanel(document.getElementById('other') as HTMLElement, new FixtureTransport())
    log.textContent = 'second mount: mounted'
  } catch (error) {
    log.textContent = `second mount: ${(error as Error).message}`
  }
}

addEventListener('keydown', (event) => (log.textContent = `host keydown: ${event.key}`))
toggle.addEventListener('click', switched)
document.getElementById('again')?.addEventListener('click', again)
