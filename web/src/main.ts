// The page TouchDesigner serves (`panel.html`): the panel as the whole page, linked to TouchDesigner by its socket.
// It keeps the screen of its device on.
import { mountPanel } from './panel'
import { SocketTransport } from './socket'
import { keepAwake } from './wake'

mountPanel(document.getElementById('app') as HTMLElement, new SocketTransport(), { page: true })
keepAwake()
