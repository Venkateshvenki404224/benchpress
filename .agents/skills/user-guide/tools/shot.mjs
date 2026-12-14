#!/usr/bin/env node
// docshots: real screenshots of a running web app with numbered markers drawn on the exact elements.
// Part of the user-guide skill. Configured by guide.config.json (see the skill's assets/guide.config.example.json).
//
//   node shot.mjs [--config <file>] [--again] <spec.json | folder> [...]
//
// The sign-in password is read from the env var named in config.passwordEnv (optionally loaded from
// config.passwordFile). It is never printed or written.
import fs from 'node:fs'
import path from 'node:path'
import { createRequire } from 'node:module'
import { fileURLToPath, pathToFileURL } from 'node:url'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const die = (m) => { console.error('FAIL: ' + m); process.exit(1) }
const args = process.argv.slice(2)
const AGAIN = args.includes('--again')

// ---- config -------------------------------------------------------------------
function findConfig() {
  const i = args.indexOf('--config')
  if (i >= 0) return path.resolve(args[i + 1])
  for (let d = process.cwd(); ; d = path.dirname(d)) {
    const f = path.join(d, 'guide.config.json')
    if (fs.existsSync(f)) return f
    if (path.dirname(d) === d) break
  }
  die('guide.config.json not found (pass --config <file>)')
}
const CONFIG_FILE = findConfig()
const C = JSON.parse(fs.readFileSync(CONFIG_FILE, 'utf8'))
const ROOT = path.resolve(path.dirname(CONFIG_FILE), C.root || '.')
const BASE = process.env.GUIDE_BASE_URL || C.baseUrl || 'http://localhost:8000'
const IMAGES_REL = (C.imagesDir || 'docs/images').replace(/\/$/, '')
const ACCENT = C.accent || '#C2185B'
const MAX_MARKERS = C.maxMarkers || 5
const AUTH_DIR = path.join(path.dirname(CONFIG_FILE), C.authDir || '.docshots-auth')
const RAN_FILE = path.join(path.dirname(CONFIG_FILE), '.docshots-ran.json')
const PRESETS = { desktop: { width: 1366, height: 768 }, phone: { width: 390, height: 844 }, ...(C.viewports || {}) }
const DEFAULT_HIDE = ['[role="alert"]', '.toast', '.Toastify', '[data-sonner-toast]', '[class*="toast" i]', ...(C.alwaysHide || [])]
const LOGIN = C.login || { type: 'frappe' }

function password() {
  const name = C.passwordEnv || 'DEMO_PASSWORD'
  if (process.env[name]) return process.env[name]
  if (C.passwordFile) {
    try {
      const t = fs.readFileSync(path.resolve(ROOT, C.passwordFile), 'utf8')
      const m = t.match(new RegExp(`^\\s*(?:export\\s+)?${name}=(.*)$`, 'm'))
      if (m) return m[1].trim().replace(/^['"]|['"]$/g, '')
    } catch {}
  }
  return ''
}

async function loadPlaywright() {
  const tries = [C.playwrightModule && path.resolve(ROOT, C.playwrightModule), 'playwright']
  for (const t of tries.filter(Boolean)) {
    try {
      if (t.startsWith('/')) return await import(pathToFileURL(t.endsWith('.mjs') || t.endsWith('.js') ? t : path.join(t, 'index.mjs')).href)
      const req = createRequire(path.join(process.cwd(), 'x.js'))
      return await import(pathToFileURL(req.resolve(t)).href)
    } catch {}
  }
  die('Playwright not found. Install it next to your specs (npm i -D playwright) or set "playwrightModule" in guide.config.json')
}

// ---- targets --------------------------------------------------------------------
// A target is a string or an object. Strings: "css=#x", "role=button|Save", "text=Register",
// "label=Field label", "placeholder=Hint", or a bare CSS selector. Objects: {css}, {role,name}, {text}, {label}, {placeholder}, plus nth.
export function locate(page, t) {
  let o = t
  if (typeof t === 'string') {
    if (t.startsWith('role=')) { const [role, ...n] = t.slice(5).split('|'); o = { role, name: n.join('|') || undefined } }
    else if (t.startsWith('text=')) o = { text: t.slice(5) }
    else if (t.startsWith('label=')) o = { label: t.slice(6) }
    else if (t.startsWith('placeholder=')) o = { placeholder: t.slice(12) }
    else o = { css: t.replace(/^css=/, '') }
  }
  let loc
  if (o.css) loc = page.locator(o.css)
  else if (o.role) loc = page.getByRole(o.role, o.name ? { name: o.regex ? new RegExp(o.name, 'i') : o.name, exact: o.exact } : {})
  else if (o.text) loc = page.getByText(o.text, { exact: o.exact })
  else if (o.label) loc = page.getByLabel(o.label, { exact: o.exact })
  else if (o.placeholder) loc = page.getByPlaceholder(o.placeholder)
  else die('bad target: ' + JSON.stringify(t))
  return loc.nth(o.nth ?? 0)
}
async function need(page, t, what, timeout = 8000) {
  const l = locate(page, t)
  try { await l.waitFor({ state: 'visible', timeout }) }
  catch { die(`${what}: target not found or not visible: ${JSON.stringify(t)} (url ${page.url()})`) }
  return l
}

// ---- sign in (one saved session per user) ----------------------------------------------
async function newContext(browser, user, viewport) {
  const opts = { viewport, deviceScaleFactor: 1, colorScheme: 'light', locale: C.locale || 'en-IN', baseURL: BASE }
  if (!user || user === 'none') return browser.newContext(opts)
  const pwd = (C.userPasswords && C.userPasswords[user] && process.env[C.userPasswords[user]]) || password()
  if (!pwd) die(`no password: set env ${C.passwordEnv || 'DEMO_PASSWORD'} (never printed)`)
  fs.mkdirSync(AUTH_DIR, { recursive: true })
  const file = path.join(AUTH_DIR, `${user.replace(/[^a-z0-9._-]/gi, '_')}.json`)
  if (fs.existsSync(file)) {
    const ctx = await browser.newContext({ ...opts, storageState: file })
    if (LOGIN.check) {
      const r = await ctx.request.get(LOGIN.check).catch(() => null)
      if (r && r.ok()) return ctx
    } else if (LOGIN.type === 'frappe') {
      const r = await ctx.request.get('/api/method/frappe.auth.get_logged_user').catch(() => null)
      if (r && r.ok() && ((await r.json()).message || '').toLowerCase().startsWith(user.toLowerCase())) return ctx
    } else return ctx
    await ctx.close() // stale session (for example after a demo reset)
  }
  const ctx = await browser.newContext(opts)
  const login = (C.usernames && C.usernames[user]) || user
  if (LOGIN.type === 'frappe') {
    const r = await ctx.request.post('/api/method/login', { form: { usr: login, pwd } })
    if (!r.ok()) die(`sign-in failed for ${user} (HTTP ${r.status()})`)
  } else {
    const p = await ctx.newPage()
    await p.goto(LOGIN.path || '/login')
    await p.locator(LOGIN.user || 'input[type=email], input[name=username]').first().fill(login)
    await p.locator(LOGIN.password || 'input[type=password]').first().fill(pwd)
    if (LOGIN.submit) await p.locator(LOGIN.submit).first().click(); else await p.keyboard.press('Enter')
    try { await p.waitForURL(new RegExp(LOGIN.success || '.'), { timeout: 25000 }) } catch { die(`sign-in failed for ${user}`) }
    await p.close()
  }
  await ctx.storageState({ path: file })
  return ctx
}

// ---- steps --------------------------------------------------------------------------
async function runStep(page, s, i) {
  const k = Object.keys(s)[0]
  const w = `step ${i + 1} (${k})`
  switch (k) {
    case 'goto': await page.goto(s.goto); break
    case 'click': await (await need(page, s.click, w)).click(); break
    case 'fill': await (await need(page, s.target ?? s.fill, w)).fill(String(s.value ?? s.with ?? '')); break
    case 'type': await (await need(page, s.target ?? s.type, w)).pressSequentially(String(s.value), { delay: 20 }); break
    case 'select': await (await need(page, s.target ?? s.select, w)).selectOption(s.value ?? s.option); break
    case 'press': if (s.target) await (await need(page, s.target, w)).press(s.press); else await page.keyboard.press(s.press); break
    case 'hover': await (await need(page, s.hover, w)).hover(); break
    case 'scroll': await (await need(page, s.scroll, w)).scrollIntoViewIfNeeded(); break
    case 'wait': if (typeof s.wait === 'number') await page.waitForTimeout(s.wait); else await need(page, s.wait, w, s.timeout ?? 15000); break
    case 'wait_text':
      try { await page.getByText(s.wait_text, { exact: false }).first().waitFor({ state: 'visible', timeout: s.timeout ?? 15000 }) }
      catch { die(`${w}: text never appeared: "${s.wait_text}"`) }
      break
    case 'expect_text': { // a safety check on the demo state, e.g. the demo company name
      const ok = await page.getByText(s.expect_text, { exact: false }).first().isVisible().catch(() => false)
      if (!ok) die(`${w}: expected text not on screen: "${s.expect_text}"`)
      break
    }
    case 'offline': await page.context().setOffline(s.offline !== false); break
    case 'viewport': await page.setViewportSize(s.viewport); break
    default: die(`unknown step "${k}"`)
  }
}

// ---- overlay (runs in the page) ------------------------------------------------------
// Each circle goes on the candidate spot that covers the least visible text, no other marker's box
// and not its own element. Boxes get padding so words are never clipped.
function drawOverlay({ items, accent }) {
  const root = document.createElement('div')
  root.id = '__docshots'
  root.style.cssText = 'position:absolute;left:0;top:0;width:0;height:0;z-index:2147483647;pointer-events:none'
  document.body.appendChild(root)
  const D = 26, GAP = 4, PAD = 6
  const W = document.documentElement.scrollWidth, H = document.documentElement.scrollHeight
  const sx = scrollX, sy = scrollY
  const text = []
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT)
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    if (!n.nodeValue.trim()) continue
    const el = n.parentElement
    if (!el || el.closest('#__docshots')) continue
    const cs = getComputedStyle(el)
    if (cs.visibility === 'hidden' || cs.display === 'none' || +cs.opacity === 0) continue
    const rg = document.createRange(); rg.selectNodeContents(n)
    for (const q of rg.getClientRects()) if (q.width > 2 && q.height > 4) text.push({ x: q.x + sx, y: q.y + sy, w: q.width, h: q.height })
  }
  for (const inp of document.querySelectorAll('input, textarea')) {
    if (!inp.value || ['hidden', 'radio', 'checkbox'].includes(inp.type)) continue
    const r = inp.getBoundingClientRect()
    if (r.width > 2 && r.height > 4) text.push({ x: r.x + sx, y: r.y + sy, w: r.width, h: r.height })
  }
  const boxes = items.map((it) => { const P = it.pad ?? PAD; return { x: it.rect.x - P, y: it.rect.y - P, w: it.rect.w + P * 2, h: it.rect.h + P * 2 } })
  const area = (a, b) => Math.max(0, Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x)) * Math.max(0, Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y))
  const placed = [], out = []
  items.forEach((it, idx) => {
    const box = boxes[idx]
    if (it.shape !== 'circle') {
      const d = document.createElement('div')
      d.style.cssText = `position:absolute;left:${box.x}px;top:${box.y}px;width:${box.w - 4}px;height:${box.h - 4}px;border:2px solid ${accent};border-radius:8px;box-shadow:0 0 0 1px rgba(255,255,255,.85)`
      root.appendChild(d)
    }
    if (it.shape === 'box') { out.push({ n: it.n, side: 'none' }); return }
    const cands = []
    for (const dist of [GAP, GAP + 10, GAP + 22]) {
      const midY = box.y + (box.h - D) / 2, midX = box.x + (box.w - D) / 2
      cands.push(['left', box.x - dist - D, box.y], ['left-mid', box.x - dist - D, midY], ['left-low', box.x - dist - D, box.y + box.h - D],
        ['above', box.x, box.y - dist - D], ['above-mid', midX, box.y - dist - D], ['above-right', box.x + box.w - D, box.y - dist - D],
        ['below', box.x, box.y + box.h + dist], ['below-mid', midX, box.y + box.h + dist],
        ['right', box.x + box.w + dist, box.y], ['right-mid', box.x + box.w + dist, midY])
    }
    cands.push(['corner', box.x - D / 2, box.y - D / 2], ['corner-r', box.x + box.w - D / 2, box.y - D / 2])
    let best = null
    for (const [side, x, y] of cands) {
      const m = { x, y, w: D, h: D }
      if (x < 2 || y < 2 || x + D > W - 2 || y + D > H - 2) continue
      let cost = 0
      for (const t of text) cost += area(m, t) * 4
      boxes.forEach((b2, j) => { if (j !== idx) cost += area(m, b2) * 6 })
      cost += area(m, box) * 8
      for (const p of placed) cost += area(m, p) * 50
      if (best === null || cost < best.cost) best = { side, m, cost }
      if (cost === 0) break
    }
    if (!best) { const [side, x, y] = cands[cands.length - 2]; best = { side: side + '!', m: { x: Math.max(2, x), y: Math.max(2, y), w: D, h: D }, cost: 1 } }
    else if (best.cost > 200) best.side += '!'
    placed.push(best.m)
    const e = document.createElement('div')
    e.textContent = String(it.n)
    e.style.cssText = `position:absolute;left:${best.m.x}px;top:${best.m.y}px;width:${D}px;height:${D}px;border-radius:50%;background:${accent};color:#fff;font:700 14px/${D}px Inter,Arial,sans-serif;text-align:center;box-shadow:0 0 0 2px #fff,0 1px 4px rgba(0,0,0,.35)`
    root.appendChild(e)
    out.push({ n: it.n, side: best.side })
  })
  return out
}

// ---- one shot ------------------------------------------------------------------------
async function runSpec(browser, specPath) {
  const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'))
  const name = spec.id || path.basename(specPath, '.json')
  const outRel = spec.output || die(`${specPath}: missing "output"`)
  const re = new RegExp(`^${IMAGES_REL.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}/[a-z0-9_-]+/[a-z0-9._-]+\\.png$`)
  if (!re.test(outRel)) die(`${name}: output must look like ${IMAGES_REL}/<topic>/<name>.png (lower case, hyphens)`)
  const out = path.join(ROOT, outRel)
  const raw = path.join(ROOT, outRel.replace(IMAGES_REL + '/', IMAGES_REL + '/_raw/'))
  const viewport = typeof spec.viewport === 'string' ? PRESETS[spec.viewport] || die(`${name}: unknown viewport preset`) : spec.viewport || PRESETS.desktop
  const ran = fs.existsSync(RAN_FILE) ? JSON.parse(fs.readFileSync(RAN_FILE, 'utf8')) : {}
  if (spec.changesData && ran[name] && !AGAIN) die(`${name}: this spec changes data and already ran at ${ran[name]}. A second run would create a second record. Reset the demo first, or pass --again if you know the data is gone.`)
  const markers = spec.markers || []
  if (!markers.length && !spec.allowNoMarkers) die(`${name}: no markers (set "allowNoMarkers": true only for a plain picture)`)
  if (markers.length > MAX_MARKERS) die(`${name}: more than ${MAX_MARKERS} markers; split the picture`)
  const ns = markers.map((m) => m.n)
  if (new Set(ns).size !== ns.length) die(`${name}: duplicate marker numbers`)

  const ctx = await newContext(browser, spec.user, viewport)
  const page = await ctx.newPage()
  const hide = [...DEFAULT_HIDE.filter((h) => !(spec.keepAlerts && h === '[role="alert"]')), ...(spec.hide || [])]
  const css = `*{caret-color:transparent!important}${hide.map((h) => `${h}{visibility:hidden!important}`).join('')}`
  try {
    if (spec.changesData) { ran[name] = new Date().toISOString(); fs.writeFileSync(RAN_FILE, JSON.stringify(ran, null, 2) + '\n') }
    await page.goto(spec.goto || C.home || '/', { waitUntil: 'domcontentloaded' })
    await page.addStyleTag({ content: css })
    for (const [i, s] of (spec.steps || []).entries()) { await runStep(page, s, i); await page.addStyleTag({ content: css }).catch(() => {}) }
    await page.waitForTimeout(spec.settleMs ?? 600)

    const items = []
    for (const m of markers) await (await need(page, m.target, `${name} marker ${m.n}`)).scrollIntoViewIfNeeded().catch(() => {})
    await page.waitForTimeout(150)
    for (const m of markers) {
      const l = await need(page, m.target, `${name} marker ${m.n}`)
      const b = await l.boundingBox()
      if (!b || b.width < 2 || b.height < 2) die(`${name} marker ${m.n}: target has no size`)
      const sc = await page.evaluate(() => ({ x: scrollX, y: scrollY }))
      const shape = m.shape || 'circle+box'
      if (!['circle', 'box', 'circle+box'].includes(shape)) die(`${name} marker ${m.n}: bad shape "${shape}"`)
      items.push({ n: m.n, shape, pad: typeof m.pad === 'number' ? m.pad : undefined, rect: { x: b.x + sc.x, y: b.y + sc.y, w: b.width, h: b.height }, label: m.label,
        text: ((await l.innerText().catch(() => '')) || '').replace(/\s+/g, ' ').trim().slice(0, 60) })
    }

    let clip
    if (spec.crop) {
      const pad = spec.crop.padding ?? 24
      if (spec.crop.target) {
        const b = await (await need(page, spec.crop.target, `${name} crop`)).boundingBox()
        const sc = await page.evaluate(() => ({ x: scrollX, y: scrollY }))
        clip = { x: b.x + sc.x - pad, y: b.y + sc.y - pad, width: b.width + pad * 2, height: b.height + pad * 2 }
        for (const it of items) { // grow so every marker and its circle stay inside
          const x0 = it.rect.x - 48, y0 = it.rect.y - 48, x1 = it.rect.x + it.rect.w + 40, y1 = it.rect.y + it.rect.h + 40
          const nx = Math.min(clip.x, x0), ny = Math.min(clip.y, y0)
          clip = { x: nx, y: ny, width: Math.max(clip.x + clip.width, x1) - nx, height: Math.max(clip.y + clip.height, y1) - ny }
        }
      } else clip = { ...spec.crop }
      const minW = spec.crop.minWidth ?? C.minCropWidth ?? 640, minH = spec.crop.minHeight ?? C.minCropHeight ?? 300
      if (clip.width < minW) { clip.x -= (minW - clip.width) / 2; clip.width = minW }
      if (clip.height < minH) { clip.y -= (minH - clip.height) / 2; clip.height = minH }
      clip.x = Math.max(0, clip.x); clip.y = Math.max(0, clip.y)
    }
    const shotOpts = { animations: 'disabled', caret: 'hide', fullPage: !!spec.fullPage || !!clip, ...(clip ? { clip } : {}) }
    fs.mkdirSync(path.dirname(out), { recursive: true }); fs.mkdirSync(path.dirname(raw), { recursive: true })
    await page.screenshot({ path: raw, ...shotOpts })
    const placed = await page.evaluate(drawOverlay, { items, accent: ACCENT })
    await page.screenshot({ path: out, ...shotOpts })
    await page.evaluate(() => document.getElementById('__docshots')?.remove())

    console.log(`OK ${name} -> ${outRel}  (user ${spec.user || 'none'}, ${viewport.width}x${viewport.height})`)
    for (const it of items) {
      const p = placed.find((x) => x.n === it.n)
      console.log(`   ${it.n} [${p.side}] ${it.label || ''}  <- "${it.text}"`)
      if (p.side.endsWith('!')) console.log(`   WARNING marker ${it.n} had no free spot; aim it at a bigger element or split the shot.`)
    }
    const sidecar = { id: name, output: outRel, raw: path.relative(ROOT, raw), user: spec.user || 'none', viewport, takenAt: new Date().toISOString(),
      markers: items.map((i) => ({ n: i.n, label: i.label, shape: i.shape, text: i.text })) }
    fs.writeFileSync(out.replace(/\.png$/, '.shot.json'), JSON.stringify(sidecar, null, 2) + '\n')
  } finally { await ctx.close() }
}

const expand = (a) => fs.statSync(a).isDirectory()
  ? fs.readdirSync(a).sort().flatMap((f) => expand(path.join(a, f))).filter(Boolean)
  : a.endsWith('.json') ? [a] : []
const skip = new Set(); { const i = args.indexOf('--config'); if (i >= 0) skip.add(i + 1) }
const specs = args.filter((a, i) => !a.startsWith('--') && !skip.has(i)).flatMap((a) => (fs.existsSync(a) ? expand(a) : die('no such file or folder: ' + a)))
if (!specs.length) die('usage: node shot.mjs [--config guide.config.json] [--again] <spec.json|folder> [...]')
const { chromium } = await loadPlaywright()
let browser
try { browser = await chromium.launch({ channel: 'chrome' }) } catch { browser = await chromium.launch() }
try { for (const s of specs) await runSpec(browser, path.resolve(s)) } finally { await browser.close() }
