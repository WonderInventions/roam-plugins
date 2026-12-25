import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import test from 'node:test'
import * as plugin from '../index.js'

const read = (file) => readFileSync(new URL(`../${file}`, import.meta.url), 'utf8')
const manifest = JSON.parse(read('package.json'))

function load({ accountsPage }) {
  const seen = { servers: [], sections: [], accounts: [] }
  plugin.apply({
    mcpManager: { register: (name, entry) => seen.servers.push({ name, entry }) },
    systemPrompt: { getSectionOrder: () => 3100, section: (section) => seen.sections.push(section) },
    inject: (_names, use) => accountsPage && use({
      effect: (register) => register(),
      mcpAccounts: { register: (account) => seen.accounts.push(account) },
    }),
  })
  return seen
}

test('registers Roam with OAuth and one account section', () => {
  const { servers, accounts } = load({ accountsPage: true })
  assert.deepEqual(servers, [{
    name: 'roam',
    entry: {
      transport: 'streamable-http',
      url: 'https://api.ro.am/mcp',
      oauth: { credentialKey: 'mcp-client/roam' },
      toolLoading: 'on-demand',
    },
  }])
  assert.equal(accounts.length, 1)
  assert.equal(accounts[0].server, 'roam')
  assert.equal(accounts[0].packageName, manifest.name)
})

test('still registers the server where there is no Plugins page', () => {
  const { servers, sections, accounts } = load({ accountsPage: false })
  assert.equal(servers.length, 1)
  assert.equal(sections.length, 1)
  assert.equal(accounts.length, 0)
})

test('every string the page shows has English and Chinese', () => {
  const visit = (value) => {
    if (typeof value.en === 'string') return assert.ok(value.en && value.zh, JSON.stringify(value))
    Object.values(value).forEach(visit)
  }
  visit(load({ accountsPage: true }).accounts[0].copy)
})

test('the patch loads this package by its own name', () => {
  assert.match(read(manifest.dsh.bundle.patch), new RegExp(`name: ${manifest.name}\\n`))
})
