#!/usr/bin/env node
import { execFileSync } from 'node:child_process'
import { constants, existsSync } from 'node:fs'
import { copyFile, mkdir, mkdtemp, readFile, readdir, realpath, rm, stat, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { dirname, join, isAbsolute, relative, resolve, sep } from 'node:path'
import { parseArgs } from 'node:util'
import { chromium } from 'playwright'
import { checkResources } from './resources.js'
import { profile, withHost } from './runtime.js'

const usage = 'node deliver.js WEB_DIR|PAGE.html OUTPUT.lanlet --cli PATH [--id ID --name NAME --entry index.html --version 1.0.0] [--previous OLD.lanlet] [--scenario STEPS.json]'
const fail = message => { throw Error(message) }
const json = async file => JSON.parse(await readFile(file, 'utf8'))

async function stage(source, dest) {
  const files = new Set()
  let bytes = 0
  async function walk(path) {
    await mkdir(join(dest, path))
    for (const item of await readdir(join(source, path), { withFileTypes: true })) {
      if (item.name.startsWith('.')) continue
      const name = path + item.name
      // A CLI library can have any --data path. Never include its device identity or state.
      if (/^(node-identity\.json|store\.lock|pack-access\.json|personal-desktop\.json)$/i.test(item.name))
        fail('Move the Lanlet data library outside the Web output: ' + name)
      if (/^(node_modules|lanlet_data)$/i.test(item.name) ||
          /\.(lanlet|jks|keystore|pem|pfx|p12|key|lanlet-save\.json)$/i.test(name))
        fail('Remove private or build files from the Web output: ' + name)
      if (item.isDirectory()) await walk(name + '/')
      else if (item.isFile()) {
        bytes += (await stat(join(source, name))).size
        files.add(name)
        if (files.size > 4096 || bytes > 200 * 1024 * 1024) fail('Web build exceeds pack limits')
        await copyFile(join(source, name), join(dest, name))
      } else fail('Unsupported link or file: ' + name)
    }
  }
  if ((await stat(source)).isFile()) {
    if (!/\.html?$/i.test(source)) fail('Expected a static directory or self-contained HTML file')
    await mkdir(dest)
    await copyFile(source, join(dest, 'index.html'))
    files.add('index.html')
  } else {
    await walk('')
  }
  return files
}

async function manifest(root, files, args) {
  const path = join(root, 'manifest.json')
  const original = files.has('manifest.json') ? await json(path) : {}
  if (files.has('manifest.json') && (!original?.id || !original.version || !original.entry))
    fail('manifest.json is reserved. Rename the Web App Manifest and update its link in the build.')
  if (args.id && original.id && args.id !== original.id) fail('Cannot change existing manifest ID')
  const pack = { entry: 'index.html', version: '1.0.0', ...original }
  for (const field of ['id', 'name', 'version', 'entry']) {
    if (args[field] !== undefined) pack[field] = args[field]
    if (typeof pack[field] !== 'string' || !pack[field]) fail('Specify --' + field)
  }
  if (!files.has('manifest.json') || Object.keys(pack).some(key => pack[key] !== original[key]))
    await writeFile(path, JSON.stringify(pack) + '\n')
  files.add('manifest.json')
  return pack
}

function scenario(data, update) {
  const phases = update ? ['before', 'updated', 'recipient'] : ['first', 'recipient']
  for (const key of Object.keys(data)) if (!phases.includes(key)) fail('Unexpected scenario phase: ' + key)
  for (const phase of phases) {
    const steps = data[phase]
    if (!Array.isArray(steps) || !steps.some(step => step.text || step.visible))
      fail('Scenario needs a text or visible check in ' + phase)
  }
  return data
}

async function deliver(dir, output, args, work) {
  const cli = resolve(args.cli)
  const run = (...commands) => execFileSync(cli, commands, {
    encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], timeout: 60000, windowsHide: true
  }).trim()
  const check = file => {
    const match = run('check', file).match(/^(\S+) (\S+)\s+sha256 ([a-f0-9]{64})$/)
    if (!match) fail('Unexpected CLI check result')
    return { id: match[1], version: match[2], sha256: match[3] }
  }
  const root = join(work, 'web'), candidate = join(work, 'new.lanlet')
  const files = await stage(dir, root)
  const pack = await manifest(root, files, args)
  const referenced = await checkResources(root, files, pack.entry)
  const actions = args.scenario ? scenario(await json(args.scenario), args.previous) : {}
  run('pack', root, candidate)
  const info = check(candidate)
  if (info.id !== pack.id || info.version !== pack.version) fail('Packed identity mismatch')
  const previous = args.previous && check(args.previous)
  if (previous && (previous.id !== info.id || previous.version === info.version))
    fail('Update needs the same ID and a higher version')
  const existing = existsSync(output)
  if (existing && check(output).sha256 !== info.sha256) fail('Choose a new output file. Existing bytes differ.')
  const browser = await chromium.launch({ executablePath: process.env.LANLET_CHROMIUM, args: ['--no-proxy-server'] })
  const phases = []
  try {
    const library = join(work, 'library'), recipient = join(work, 'recipient')
    let play, initialOrigin
    if (previous) {
      run('--data', library, 'install', args.previous)
      await withHost(cli, library, previous, async origin => {
        initialOrigin = origin
        play = await profile(browser, origin)
        await play('before', actions.before)
        phases.push('before')
      })
    }
    run('--data', library, 'install', candidate)
    await withHost(cli, library, info, async origin => {
      if (previous && initialOrigin !== origin) fail('Origin changed across update')
      play ??= await profile(browser, origin)
      const phase = previous ? 'updated' : 'first'
      await play(phase, actions[phase])
      phases.push(phase)
    })
    const relay = join(work, 'relay.lanlet')
    run('--data', library, 'export', info.id, relay)
    if (check(relay).sha256 !== info.sha256) fail('Export differs from original')
    run('--data', recipient, 'install', relay)
    await withHost(cli, recipient, info, async origin => {
      const fresh = await profile(browser, origin)
      await fresh('recipient', actions.recipient)
      phases.push('recipient')
    })
    const again = join(work, 'again.lanlet')
    run('--data', recipient, 'export', info.id, again)
    if (check(again).sha256 !== info.sha256) fail('Recipient export differs from original')
  } finally {
    await browser.close()
  }
  const report = {
    ok: true, ...info, name: pack.name, entry: pack.entry, file: output,
    cli: run('version'), chromium: browser.version(), files: files.size, referenced,
    previous, phases, verification: args.scenario ? 'scenario' : 'launch only',
    network: 'same-origin browser requests only', reexport: 'identical'
  }
  if (!existing) await copyFile(candidate, output, constants.COPYFILE_EXCL)
  return report
}

function inside(directory, file) {
  const path = relative(directory, file)
  return !isAbsolute(path) && path !== '..' && !path.startsWith('..' + sep)
}

async function main() {
  const { values, positionals } = parseArgs({
    allowPositionals: true, options: Object.fromEntries(
      ['cli', 'id', 'name', 'entry', 'version', 'previous', 'scenario'].map(key => [key, { type: 'string' }])
    )
  })
  if (positionals.length !== 2 || !values.cli || !/\.(lanlet|zip)$/i.test(positionals[1])) fail(usage)
  const dir = await realpath(positionals[0]), output = resolve(positionals[1])
  if (inside(dir, output)) fail('Choose an output outside the Web build')
  await mkdir(dirname(output), { recursive: true })
  if (inside(dir, await realpath(dirname(output))) || inside(dir, await realpath(tmpdir())))
    fail('Keep the output and temporary directory outside the Web build')
  const work = await mkdtemp(join(tmpdir(), 'lanlet-'))
  try {
    return await deliver(dir, output, values, work)
  } finally {
    await rm(work, { recursive: true, force: true, maxRetries: 3 })
  }
}

main().then(result => console.log(JSON.stringify(result))).catch(error => {
  console.error(JSON.stringify({ ok: false, error: error.stderr?.trim() || error.message }))
  process.exitCode = 1
})
