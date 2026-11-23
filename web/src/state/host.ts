// The host of the panel: TouchDesigner, over a socket at the address of the page. Only this module talks to it; a
// host in the browser (TS core, Web MIDI) replaces it. Messages: `spec/protocol.json`.
import type { ToHost, ToPage } from '../protocol'

const RETRY_MS = 2000
let socket: WebSocket | null = null

export function send(message: ToHost): void {
  if (socket?.readyState === WebSocket.OPEN) socket.send(JSON.stringify(message))
}

// Opens the socket: `receive` gets every message. `closed` is called when the host is gone, or when it closed a
// socket without the key of its session (the query of the address). The page then tries again.
export function connect(receive: (message: ToPage) => void, closed: () => void): void {
  socket = new WebSocket(`ws://${location.host}/${location.search}`)
  socket.addEventListener('message', (event: MessageEvent<string>) => receive(JSON.parse(event.data)))
  socket.addEventListener('close', () => {
    closed()
    setTimeout(() => connect(receive, closed), RETRY_MS)
  })
}
