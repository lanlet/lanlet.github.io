// Follow references from the actual entry. URL resolution and case must match
// the HTTP Host, including when the creator is building on Windows.
import { readFile } from 'node:fs/promises'
import { join } from 'node:path'
import { parse as html } from 'parse5'
import postcss from 'postcss'
import values from 'postcss-value-parser'
import { init, parse as modules } from 'es-module-lexer'

const origin = 'http://pack.invalid'
const local = file => new URL('/' + file.split('/').map(encodeURIComponent).join('/'), origin)

function css(source, add) {
  function urls(value) {
    values(value).walk(node => {
      if (node.type === 'function' && node.value.toLowerCase() === 'url') {
        add(node.nodes[0]?.value)
        return false
      }
    })
  }
  const sheet = postcss.parse(source, { from: undefined })
  sheet.walkDecls(rule => urls(rule.value))
  sheet.walkAtRules(/^import$/i, rule => {
    const first = values(rule.params).nodes[0]
    if (first?.type === 'string') add(first.value)
    else urls(rule.params)
  })
}

function javascript(source, add) {
  for (const { n } of modules(source)[0]) {
    // Bare specifiers may be resolved by an import map. Exercise in Chromium.
    if (n && /^(?:\.{0,2}\/|[a-z][\w+.-]*:)/i.test(n)) add(n)
  }
}

function markup(source, base, reference) {
  const nodes = []
  function collect(node) {
    if (node.tagName) nodes.push({
      tag: node.tagName, attrs: Object.fromEntries(node.attrs.map(a => [a.name, a.value])),
      text: node.childNodes.map(n => n.value || '').join('')
    })
    for (const child of node.childNodes || []) collect(child)
    if (node.content) collect(node.content)
  }
  collect(html(source))
  const href = nodes.find(n => n.tag === 'base' && 'href' in n.attrs)?.attrs.href
  if (href) base = new URL(href, base)
  const add = url => reference(url, base)
  for (const { tag, attrs: a, text } of nodes) {
    if (['script', 'img', 'audio', 'video', 'source', 'track', 'iframe', 'embed', 'input'].includes(tag))
      add(a.src)
    if (tag === 'video') add(a.poster)
    if (tag === 'image' || tag === 'use' ||
        (tag === 'link' && /\b(stylesheet|icon|manifest|preload|modulepreload)\b/i.test(a.rel))) add(a.href)
    if (a.srcset && !/data:/i.test(a.srcset))
      for (const item of a.srcset.split(',')) add(item.trim().split(/\s+/)[0])
    if (a.style) css(a.style, add)
    if (tag === 'style') css(text, add)
    if (tag === 'script' && !a.src && (!a.type || /module|javascript/i.test(a.type))) javascript(text, add)
  }
}

export async function checkResources(root, files, entry) {
  if (!files.has(entry)) throw Error('Missing HTML entry: ' + entry)
  await init
  const queue = new Set([entry]), issues = new Set()
  for (const file of queue) {
    function reference(raw, base = local(file)) {
      if (!raw || raw.startsWith('#') || /^(data|blob):/i.test(raw)) return
      const url = new URL(raw, base)
      if (url.origin !== origin || url.protocol !== 'http:') {
        issues.add(file + ' → external resource: ' + url.origin + url.pathname)
        return
      }
      const name = decodeURIComponent(url.pathname.slice(1))
      if (!name || name.startsWith('_lanlet/')) return
      if (files.has(name)) queue.add(name)
      else if (files.has(name.replace(/\/?$/, '/index.html'))) queue.add(name.replace(/\/?$/, '/index.html'))
      else issues.add(file + ' → missing resource: ' + name)
    }
    if (!/\.(html?|svg|css|m?js)$/i.test(file)) continue
    const source = await readFile(join(root, file), 'utf8')
    try {
      if (/\.css$/i.test(file)) css(source, reference)
      else if (/\.m?js$/i.test(file)) javascript(source, reference)
      else markup(source, local(file), reference)
    } catch (error) {
      issues.add(file + ': ' + error.message)
    }
  }
  if (issues.size) throw Error([...issues].join('\n'))
  return queue.size
}
