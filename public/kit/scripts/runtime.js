import { spawn } from 'node:child_process'
import { once } from 'node:events'
import { setTimeout as delay } from 'node:timers/promises'
import { createInterface } from 'node:readline'
import { createHash } from 'node:crypto'

export async function withHost(cli, library, pack, use) {
  const server = spawn(cli, ['--data', library, 'serve', '--port', '0'], {
    stdio: ['ignore', 'pipe', 'pipe'], windowsHide: true
  })
  let stderr = '', timer
  server.stderr.on('data', data => { stderr += data })
  const stopped = once(server, 'close').catch(() => {})
  try {
    const url = await new Promise((resolve, reject) => {
      timer = setTimeout(() => reject(Error('Host startup timeout')), 30000)
      server.once('error', reject)
      server.once('close', () => reject(Error('Host stopped. Close other instances of this pack. ' + stderr)))
      createInterface({ input: server.stdout }).on('line', line => {
        const match = line.match(/http:\/\/127\.0\.0\.1:\d+\//)
        if (match) resolve(match[0])
      })
    })
    const response = await fetch(url + '_lanlet/node', { signal: AbortSignal.timeout(5000) })
    const item = (await response.json()).packs.find(p => p.id === pack.id && p.version === pack.version)
    if (!item || !Number.isInteger(item.port)) throw Error('Installed version missing from Host catalog')
    const download = await fetch(url + 'packs/' + pack.id + '.zip', { signal: AbortSignal.timeout(15000) })
    if (!download.ok || createHash('sha256').update(new Uint8Array(await download.arrayBuffer())).digest('hex') !== pack.sha256)
      throw Error('Host download differs from original package')
    await use('http://127.0.0.1:' + item.port)
  } finally {
    clearTimeout(timer)
    if (server.pid) {
      server.kill()
      const force = setTimeout(() => server.kill('SIGKILL'), 5000)
      await stopped
      clearTimeout(force)
    }
  }
}

// A scenario is data, never an executable supplied by the pack.
export async function profile(browser, origin) {
  const context = await browser.newContext({ serviceWorkers: 'block', viewport: { width: 390, height: 844 } })
  const issues = new Set()
  context.setDefaultTimeout(7000)
  context.on('weberror', event => issues.add(event.error().message))
  context.on('response', r => { if (r.status() >= 400) issues.add(r.status() + ' ' + r.url()) })
  context.on('requestfailed', r => {
    if (r.failure()?.errorText !== 'net::ERR_ABORTED') issues.add('Request failed: ' + r.url())
  })
  await context.route('**/*', route => {
    const url = new URL(route.request().url())
    if (url.origin === origin) return route.continue()
    issues.add('External request: ' + url.origin)
    return route.abort()
  })
  await context.routeWebSocket(/.*/, socket => {
    if (new URL(socket.url()).origin === origin.replace('http:', 'ws:')) socket.connectToServer()
    else {
      issues.add('External socket: ' + new URL(socket.url()).origin)
      socket.close()
    }
  })
  return async (phase, steps = []) => {
    const page = await context.newPage()
    const popup = () => issues.add('Unexpected popup. Test this flow separately.')
    context.on('page', popup)
    try {
      await page.goto(origin, { waitUntil: 'load', timeout: 15000 })
      for (const step of steps) {
        const keys = Object.keys(step)
        if (keys.length !== 1) throw Error('Expected one action per step')
        switch (keys[0]) {
          case 'click': await page.locator(step.click).click(); break
          case 'fill': await page.locator(step.fill[0]).fill(step.fill[1]); break
          case 'text': await page.getByText(step.text, { exact: false }).first().waitFor(); break
          case 'visible': await page.locator(step.visible).waitFor(); break
          case 'reload': await page.reload(); break
          default: throw Error('Unknown step: ' + keys[0])
        }
      }
      await delay(350)
      if (!await page.evaluate(() => !!(document.body?.innerText.trim() ||
        document.querySelector('canvas,svg,video,img,input,iframe')))) issues.add('Blank page')
    } catch (error) {
      issues.add(error.message)
    } finally {
      await Promise.all(context.pages().map(p => p.close()))
      context.off('page', popup)
    }
    if (issues.size) throw Error(phase + ': ' + [...issues].join('\n'))
  }
}
