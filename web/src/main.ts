// The page TouchDesigner serves (`panel.html`): the panel as the whole page, linked to TouchDesigner by its socket.
import { mountPanel } from './panel'
import { SocketTransport } from './socket'

mountPanel(document.getElementById('app') as HTMLElement, new SocketTransport(), { page: true })
