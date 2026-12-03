// The TLS certificate of the panel server in TouchDesigner (`Panelsecure`): self-signed, for the addresses of this
// machine, so a browser on another machine gets a secure context (screen wake lock) once the certificate is accepted
// there. Kept in `web/certificate/` (not in git: the key is private to the machine).
import { X509Certificate } from 'node:crypto'
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { hostname, networkInterfaces } from 'node:os'
import { join } from 'node:path'
import { generate } from 'selfsigned'

export const KEY = 'panel.key'
export const CERTIFICATE = 'panel.crt'
// Browsers refuse to trust a server certificate valid for more than 398 days, also one a user installed.
const DAYS = 397
// Made again this many days before it ends.
const MARGIN = 30
const DAY = 24 * 60 * 60 * 1000
const LOCAL = '127.0.0.1'

// The IPv4 addresses of this machine: the loopback and every network address.
export function addresses(): string[] {
  const found = Object.values(networkInterfaces()).flatMap((entries) => entries ?? [])
  const network = found.filter((entry) => entry.family === 'IPv4' && !entry.internal).map((entry) => entry.address)
  return [LOCAL, ...network]
}

// Whether the certificate `pem` holds every one of `ips` and stays valid past the margin from `now`.
export function current(pem: string, ips: string[], now: Date): boolean {
  const certificate = new X509Certificate(pem)
  const ends = new Date(certificate.validTo).getTime()
  return ends - now.getTime() > MARGIN * DAY && ips.every((ip) => certificate.checkIP(ip) !== undefined)
}

// A key and a certificate for `ips`, `localhost` and the name of this machine, valid from `now`.
export async function issue(ips: string[], now: Date): Promise<{ key: string; certificate: string }> {
  const names = ['localhost', hostname()].map((value) => ({ type: 2 as const, value }))
  const pems = await generate([{ name: 'commonName', value: 'midimap panel' }], {
    algorithm: 'sha256',
    notBeforeDate: now,
    notAfterDate: new Date(now.getTime() + DAYS * DAY),
    extensions: [
      { name: 'basicConstraints', cA: false },
      { name: 'keyUsage', digitalSignature: true, keyEncipherment: true },
      { name: 'extKeyUsage', serverAuth: true },
      { name: 'subjectAltName', altNames: [...names, ...ips.map((ip) => ({ type: 7 as const, ip }))] },
    ],
  })
  return { key: pems.private, certificate: pems.cert }
}

// Writes the key and the certificate into `folder` unless those there are current; true when written.
export async function ensure(folder: string, ips: string[], now: Date): Promise<boolean> {
  const paths = [join(folder, KEY), join(folder, CERTIFICATE)]
  if (paths.every((path) => existsSync(path)) && current(readFileSync(paths[1], 'utf8'), ips, now)) return false
  const { key, certificate } = await issue(ips, now)
  mkdirSync(folder, { recursive: true })
  writeFileSync(paths[0], key, { mode: 0o600 })
  writeFileSync(paths[1], certificate)
  return true
}
