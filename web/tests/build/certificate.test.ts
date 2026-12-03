// The certificate of the panel server (`build/certificate.ts`) in a temporary folder: written once, kept while
// current, made again for a new address and before it ends.
import { X509Certificate, createPrivateKey } from 'node:crypto'
import { mkdtempSync, readFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { afterEach, beforeEach, expect, test } from 'vitest'
import { CERTIFICATE, KEY, addresses, current, ensure, issue } from '../../build/certificate'

const NOW = new Date('2026-01-01T00:00:00Z')
const DAY = 24 * 60 * 60 * 1000
const IPS = ['127.0.0.1', '192.168.0.5']
let folder = ''

beforeEach(() => {
  folder = mkdtempSync(join(tmpdir(), 'certificate-'))
})

afterEach(() => rmSync(folder, { recursive: true }))

function later(days: number): Date {
  return new Date(NOW.getTime() + days * DAY)
}

test('the addresses start with the loopback', () => {
  expect(addresses()[0]).toBe('127.0.0.1')
})

test('an issued certificate names its addresses and localhost, and its key is its own', async () => {
  const { key, certificate } = await issue(IPS, NOW)
  const parsed = new X509Certificate(certificate)
  expect(parsed.subjectAltName).toContain('IP Address:192.168.0.5')
  expect(parsed.checkHost('localhost')).toBe('localhost')
  expect(parsed.checkPrivateKey(createPrivateKey(key))).toBe(true)
})

test('a certificate is current for its addresses until 30 days before it ends', async () => {
  const { certificate } = await issue(IPS, NOW)
  expect(current(certificate, IPS, later(360))).toBe(true)
  expect(current(certificate, IPS, later(370))).toBe(false)
  expect(current(certificate, [...IPS, '10.0.0.2'], NOW)).toBe(false)
})

test('the files are written once and kept while current', async () => {
  expect(await ensure(folder, IPS, NOW)).toBe(true)
  const first = readFileSync(join(folder, CERTIFICATE), 'utf8')
  expect(readFileSync(join(folder, KEY), 'utf8')).toContain('PRIVATE KEY')
  expect(await ensure(folder, IPS, later(1))).toBe(false)
  expect(readFileSync(join(folder, CERTIFICATE), 'utf8')).toBe(first)
})

test('a new address makes the files again', async () => {
  await ensure(folder, IPS, NOW)
  expect(await ensure(folder, [...IPS, '10.0.0.2'], NOW)).toBe(true)
  expect(current(readFileSync(join(folder, CERTIFICATE), 'utf8'), ['10.0.0.2'], NOW)).toBe(true)
})
