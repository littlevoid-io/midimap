// `fixture.html`: the panel as the whole page, as `panel.html` shows it, with the fixture host.
import { mountPanel } from '../panel'
import { FixtureTransport } from './fixture'

mountPanel(document.getElementById('app') as HTMLElement, new FixtureTransport(), { page: true })
