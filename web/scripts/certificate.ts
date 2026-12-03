// Makes the TLS certificate of the panel server (`build/certificate.ts`) in `web/certificate/`, unless the one there
// is current: `npm run certificate`. TouchDesigner runs it when `Panelsecure` turns on without one.
import { fileURLToPath } from 'node:url'
import { addresses, ensure } from '../build/certificate.ts'

const FOLDER = fileURLToPath(new URL('../certificate', import.meta.url))

const ips = addresses()
const written = await ensure(FOLDER, ips, new Date())
process.stdout.write(`${written ? 'written' : 'current'}: ${FOLDER} for ${ips.join(', ')}\n`)
