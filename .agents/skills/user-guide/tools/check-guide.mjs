#!/usr/bin/env node
// check-guide.mjs: checks a user guide against its style rules. Part of the user-guide skill.
//
//   node check-guide.mjs [--config guide.config.json] [--planned-ok] [page|folder ...]
//
// No page arguments = the whole guide, plus orphan images, README links and the plan's page list.
// One line per finding: "<file>:<line>  ERROR|WARN  <code>  <text>". Exit 1 on any ERROR.
// The demo password (config.passwordEnv / passwordFile) is searched for but never printed.
import fs from 'node:fs'
import path from 'node:path'

const argv = process.argv.slice(2)
function findConfig() {
  const i = argv.indexOf('--config')
  if (i >= 0) return path.resolve(argv[i + 1])
  for (let d = process.cwd(); ; d = path.dirname(d)) {
    const f = path.join(d, 'guide.config.json')
    if (fs.existsSync(f)) return f
    if (path.dirname(d) === d) break
  }
  console.error('guide.config.json not found (pass --config <file>)'); process.exit(2)
}
const CONFIG_FILE = findConfig()
const C = JSON.parse(fs.readFileSync(CONFIG_FILE, 'utf8'))
const ROOT = path.resolve(path.dirname(CONFIG_FILE), C.root || '.')
const GUIDE = path.join(ROOT, C.guideDir || 'docs/user-guide')
const IMAGES = path.join(ROOT, C.imagesDir || 'docs/images')
const SPECS = C.specsDir ? path.join(ROOT, C.specsDir) : null
const PLAN = C.planFile ? path.join(ROOT, C.planFile) : null
const PRODUCT = C.product || 'the product'

const BANNED = C.bannedWords || ['API', 'backend', 'database', 'server', 'JSON', 'URL', 'doctype', 'AI', 'artificial intelligence', 'smart', 'intelligent', 'simply', 'just']
const PLANNING = C.planningWords || ['UNVERIFIED', 'TODO', 'TBD']
const FIXED = C.fixedHeadings || ['Before you begin', 'Steps', 'What you should see', 'If something goes wrong', 'What to do next']
const QUICK = C.quickVersion !== false
const COMING_SOON_OK = new Set(C.comingSoonPages || [])
const POINT_WORDS = C.pointWords || ['above', 'below', 'on the right', 'on the left']
const NON_TASK = (C.nonTaskPatterns || ['(^|/)README\\.md$', '(^|/)your-day[^/]*\\.md$']).map((s) => new RegExp(s))
const CLOSING = C.closingLine === false ? null : new RegExp(`^\\*Checked against ${(C.closingProduct || PRODUCT).replace(/[.*+?^${}()|[\]\\]/g, '\\$&')} on \\d{4}-\\d{2}-\\d{2}\\.\\*\\s*$`)
const INVENTED = C.inventedLine === false ? null : (C.inventedLine || 'are invented')
const PHONE_OK = C.phoneAllowedPrefix || null
const MAX_MARKERS = C.maxMarkers || 5

const findings = []
const rel = (p) => path.relative(ROOT, p)
const add = (level, file, line, code, msg) => findings.push({ level, file: rel(file), line, code, msg })
const err = (f, l, c, m) => add('ERROR', f, l, c, m)
const warn = (f, l, c, m) => add('WARN', f, l, c, m)
function walk(dir, test, out = []) {
  if (!dir || !fs.existsSync(dir)) return out
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name)
    if (e.isDirectory()) walk(p, test, out); else if (test(p)) out.push(p)
  }
  return out
}
const isPage = (p) => p.endsWith('.md') && !path.basename(p).startsWith('_')
const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
const wordRe = (w) => new RegExp(`(?<![A-Za-z0-9_])${esc(w).replace(/ /g, '\\s+')}(?![A-Za-z0-9_])`, 'gi')
const BANNED_RES = BANNED.map((w) => [w, wordRe(w)]), PLANNING_RES = PLANNING.map((w) => [w, wordRe(w)])
const wc = (s) => (s.trim().match(/\S+/g) || []).length
const stripTargets = (s) => s.replace(/\]\([^)]*\)/g, ']()').replace(/<https?:[^>]*>/g, '')
function loadPassword() {
  const name = C.passwordEnv || 'DEMO_PASSWORD'
  if (process.env[name]) return process.env[name]
  if (C.passwordFile) try {
    const m = fs.readFileSync(path.resolve(ROOT, C.passwordFile), 'utf8').match(new RegExp(`^\\s*(?:export\\s+)?${name}=(.*)$`, 'm'))
    if (m) return m[1].trim().replace(/^['"]|['"]$/g, '')
  } catch {}
  return ''
}
const planPages = () => {
  if (!PLAN || !fs.existsSync(PLAN)) return null
  return new Set([...fs.readFileSync(PLAN, 'utf8').matchAll(/`(\d\d-[a-z0-9-]+\/[a-z0-9-]+\.md)`/g)].map((m) => m[1]))
}

const skipIdx = new Set(); { const i = argv.indexOf('--config'); if (i >= 0) skipIdx.add(i + 1) }
const args = argv.filter((a, i) => !a.startsWith('--') && !skipIdx.has(i))
const planned = new Set()
if (argv.includes('--planned-ok')) for (const p of planPages() || []) planned.add(path.join(GUIDE, p))
const whole = args.length === 0
let pages = []
if (whole) pages = walk(GUIDE, isPage).sort()
else for (const a of args) {
  const hit = [path.resolve(a), path.resolve(ROOT, a), path.resolve(GUIDE, a)].find((c) => fs.existsSync(c))
  if (!hit) { console.error(`No such page: ${a}`); process.exit(2) }
  if (fs.statSync(hit).isDirectory()) pages.push(...walk(hit, isPage)); else pages.push(hit)
}
pages = [...new Set(pages)].sort()

const linkedImages = new Set(), readmeLinks = new Set()
function checkPage(file) {
  const text = fs.readFileSync(file, 'utf8')
  const lines = text.split('\n')
  const relGuide = path.relative(GUIDE, file).split(path.sep).join('/')
  const isReadme = relGuide === 'README.md'
  const isTask = !NON_TASK.some((re) => re.test(relGuide))
  let fence = false
  const body = lines.map((l) => { if (/^\s*```/.test(l)) { fence = !fence; return { l, code: true } } return { l, code: fence } })
  const heads = []
  body.forEach(({ l, code }, i) => { if (!code) { const m = l.match(/^(#{1,6})\s+(.*?)\s*$/); if (m) heads.push({ lvl: m[1].length, t: m[2], i: i + 1 }) } })
  if (!heads.some((h) => h.lvl === 1)) err(file, 1, 'no-title', 'The page has no "# Title" line.')
  if (isTask) {
    let pos = -1
    const h2 = heads.filter((h) => h.lvl === 2)
    for (const name of FIXED) {
      const idx = h2.findIndex((h, k) => h.t === name && k > pos)
      if (idx === -1) err(file, 1, 'heading', h2.some((h) => h.t === name) ? `"## ${name}" is out of order (${FIXED.join(', ')}).` : `Missing fixed heading "## ${name}".`)
      else pos = idx
    }
    if (QUICK) {
      const qi = lines.findIndex((l) => /^>\s*\*\*Quick version\.\*\*/.test(l))
      if (qi === -1) err(file, 1, 'quick-version', 'Missing the "> **Quick version.**" box.')
      else { const st = heads.find((h) => h.t === 'Steps'); if (st && qi + 1 > st.i) err(file, qi + 1, 'quick-version', 'The Quick version box must come before "## Steps".') }
    }
  }
  if (!isReadme && CLOSING) {
    const ci = lines.findIndex((l) => CLOSING.test(l))
    if (ci === -1) err(file, lines.length, 'closing-line', `Missing the closing line "*Checked against ${C.closingProduct || PRODUCT} on YYYY-MM-DD.*".`)
    else { const last = [...lines.keys()].reverse().find((k) => lines[k].trim() !== ''); if (last !== ci) warn(file, ci + 1, 'closing-line', 'The "Checked against" line is not the last line.') }
  }
  body.forEach(({ l }, i) => {
    const n = i + 1, s = stripTargets(l)
    for (const [w, re] of BANNED_RES) { re.lastIndex = 0; if (re.test(s)) err(file, n, 'banned-word', `Banned word "${w}".`) }
    for (const [w, re] of PLANNING_RES) { re.lastIndex = 0; if (re.test(s)) err(file, n, 'planning-word', `Planning word "${w}".`) }
    if (/^\s*(?:[-*]|\d+\.)\s*\[ \]/.test(l)) err(file, n, 'empty-tickbox', 'An empty tick box is left in the page.')
    if (/<!--/.test(l)) err(file, n, 'comment', 'An HTML comment is left in the page (delete template comments).')
    if (!COMING_SOON_OK.has(relGuide) && /coming\s+soon/i.test(s)) err(file, n, 'coming-soon', '"Coming soon" appears on a page the plan does not allow it on.')
    if (PHONE_OK) for (const m of s.matchAll(/(?<!\d)(\d{5})[ -]?(\d{5})(?!\d)/g)) if (!(m[1] + m[2]).startsWith(PHONE_OK)) err(file, n, 'phone', `A 10-digit number that does not start with the invented prefix ${PHONE_OK}.`)
    for (const w of POINT_WORDS) if (wordRe(w).test(s)) warn(file, n, 'point-word', `"${w}" points at the screen. Use the marker number.`)
    if (/\bpassword\s*[:=]\s*\S+/i.test(s)) warn(file, n, 'password-text', 'A line looks like it states a password.')
  })
  const figs = []
  let inF = false
  for (let i = 0; i < lines.length; i++) {
    const l = lines[i]
    if (/^\s*```/.test(l)) { inF = !inF; continue }
    if (inF) continue
    const nc = l.replace(/`[^`]*`/g, (m) => ' '.repeat(m.length))
    for (const m of nc.matchAll(/!\[([^\]]*)\]\(([^)\s]+)(?:\s+"[^"]*")?\)/g)) figs.push({ alt: m[1], target: m[2], line: i + 1 })
    for (const m of nc.matchAll(/(?<!!)\[([^\]]*)\]\(([^)\s]+)(?:\s+"[^"]*")?\)/g)) {
      const t = m[2]
      if (/^(https?:|mailto:|tel:)/i.test(t) || t.startsWith('#')) continue
      const target = path.resolve(path.dirname(file), decodeURIComponent(t.split('#')[0]))
      if (!fs.existsSync(target)) { if (planned.has(target)) warn(file, i + 1, 'planned-link', `Link to a page not written yet: ${t}`); else err(file, i + 1, 'broken-link', `Page link does not resolve: ${t}`) }
      else if (isReadme) readmeLinks.add(target)
    }
  }
  figs.forEach((f, k) => {
    const n = f.line
    const target = path.resolve(path.dirname(file), decodeURIComponent(f.target.split('#')[0]))
    if (!fs.existsSync(target)) { err(file, n, 'broken-image', `Image link does not resolve: ${f.target}`); return }
    linkedImages.add(target)
    const sub = target.startsWith(IMAGES + path.sep) ? path.relative(IMAGES, target).split(path.sep) : []
    if (sub.length !== 2 || sub[0] === '_raw') err(file, n, 'image-folder', `Image must be ${rel(IMAGES)}/<topic>/<name>.png (not _raw): ${f.target}`)
    if (!f.alt.trim()) err(file, n, 'alt-missing', 'Image has no alt text.')
    else {
      if (/^\s*(image|screenshot|picture)\s+of\b/i.test(f.alt)) err(file, n, 'alt-style', 'Alt text starts with "Image of" or "Screenshot of".')
      if (f.alt.length > 155) warn(file, n, 'alt-long', `Alt text is ${f.alt.length} characters (155 or fewer where you can).`)
    }
    let j = n
    while (j < lines.length && lines[j].trim() === '') j++
    const cm = (lines[j] || '').match(/^\*Figure (\d+)\.\s+\S.*\*\s*$/)
    if (!cm) err(file, n, 'caption-missing', 'Image has no caption "*Figure N. One short sentence.*" right after it.')
    else if (Number(cm[1]) !== k + 1) err(file, j + 1, 'figure-number', `Caption says Figure ${cm[1]} but this is figure ${k + 1} on the page.`)
    const sj = target.replace(/\.png$/i, '.shot.json')
    let meta = null
    if (!fs.existsSync(sj)) err(file, n, 'shotjson-missing', `No .shot.json beside ${path.basename(target)} (was it made by shot.mjs?).`)
    else try { meta = JSON.parse(fs.readFileSync(sj, 'utf8')) } catch { err(file, n, 'shotjson-bad', `${path.basename(sj)} is not valid JSON.`) }
    const want = meta ? (meta.markers || []).map((m) => Number(m.n)).sort((a, b) => a - b) : null
    if (want && want.length > MAX_MARKERS) err(file, n, 'marker-count', `${want.length} markers (1 to ${MAX_MARKERS} allowed).`)
    if (want && want.some((v, idx) => v !== idx + 1)) err(file, n, 'marker-numbers', `Markers are ${want.join(',')}: they must run 1, 2, 3 with no gaps.`)
    let t = cm ? j + 1 : j
    while (t < lines.length && lines[t].trim() === '') t++
    const keyNums = []
    let hasTable = false
    if (lines[t] && /^\s*\|\s*Marker\s*\|/i.test(lines[t])) {
      hasTable = true
      for (let r = t + 2; r < lines.length && /^\s*\|/.test(lines[r]); r++) {
        const c = lines[r].split('|')[1]?.trim() || ''
        if (/^\d+$/.test(c)) keyNums.push(Number(c)); else err(file, r + 1, 'key-row', `Key row does not start with a marker number: "${c.slice(0, 20)}".`)
      }
    }
    if (want) {
      if (!want.length) { if (hasTable) warn(file, t + 1, 'key-extra', 'Image has no markers but has a key table.') }
      else if (!hasTable) err(file, n, 'key-missing', 'Image has markers but no key table ("| Marker | What it is |") under the caption.')
      else { const got = [...keyNums].sort((a, b) => a - b); if (got.join(',') !== want.join(',')) err(file, t + 1, 'key-mismatch', `Key numbers (${got.join(',') || 'none'}) differ from the image's markers (${want.join(',')}).`) }
    }
  })
  if (INVENTED && figs.length && !isReadme && !text.includes(INVENTED)) warn(file, lines.length, 'invented-line', `Missing the line saying the people in the pictures ${INVENTED}.`)
  const prose = [], steps = []
  let sec = '', f2 = false
  lines.forEach((l, i) => {
    if (/^\s*```/.test(l)) { f2 = !f2; return }
    if (f2) return
    const h = l.match(/^##\s+(.*?)\s*$/); if (h) { sec = h[1]; return }
    if (/^\s*(#|\||!\[|<!--)/.test(l) || /^\s*\*(Figure |Checked against)/.test(l) || !l.trim()) return
    const s = stripTargets(l).replace(/^\s*>\s?/, '').replace(/^\s*(?:[-*]|\d+\.)\s+/, '').replace(/\[([^\]]*)\]\(\)/g, '$1').replace(/[*_`]/g, '')
    const isStep = sec === 'Steps' && /^\s*\d+\.\s/.test(l)
    for (const x of s.split(/(?<=[.!?])\s+/).map((x) => x.trim()).filter((x) => /[A-Za-z]/.test(x))) { prose.push(wc(x)); if (isStep && wc(x) > 25) steps.push([i + 1, wc(x)]) }
  })
  for (const [ln, w] of steps) warn(file, ln, 'step-long', `A step sentence has ${w} words (25 or fewer).`)
  if (prose.length >= 5) { const avg = prose.reduce((a, b) => a + b, 0) / prose.length; if (avg > 15) warn(file, 1, 'avg-sentence', `Average sentence is ${avg.toFixed(1)} words (15 or fewer).`) }
}
for (const p of pages) checkPage(p)

if (whole) {
  const readme = path.join(GUIDE, 'README.md')
  if (!fs.existsSync(readme)) err(GUIDE, 0, 'readme-missing', 'The guide has no README.md home page.')
  for (const p of pages) if (p !== readme && !readmeLinks.has(p)) err(p, 1, 'not-in-readme', 'The guide README does not link this page.')
  const want = planPages()
  if (want) {
    let missing = 0
    for (const w of want) if (!fs.existsSync(path.join(GUIDE, w))) { missing++; err(readme, 0, 'page-missing', `Page listed in the plan is not written: ${w}`) }
    console.log(`PLAN  lists ${want.size} pages, ${want.size - missing} exist, ${missing} missing.`)
  }
  for (const png of walk(IMAGES, (p) => p.endsWith('.png') && !p.includes(`${path.sep}_raw${path.sep}`)).sort()) if (!linkedImages.has(png)) err(png, 0, 'orphan-image', 'No page links this image.')
}
const pw = loadPassword()
if (!pw) console.log(`NOTE  ${C.passwordEnv || 'DEMO_PASSWORD'} is not set: the password scan was skipped.`)
else {
  const files = [...pages, ...walk(IMAGES, (p) => p.endsWith('.shot.json')), ...walk(SPECS, (p) => p.endsWith('.json'))]
  if (whole) files.push(...walk(GUIDE, (p) => p.endsWith('.md')))
  for (const f of new Set(files)) { let t = ''; try { t = fs.readFileSync(f, 'utf8') } catch { continue } if (t.includes(pw)) err(f, 0, 'password', 'This file contains the demo password (value not shown). Remove it.') }
}
findings.sort((a, b) => a.file.localeCompare(b.file) || a.line - b.line)
for (const f of findings) console.log(`${f.file}${f.line ? ':' + f.line : ''}  ${f.level}  ${f.code}  ${f.msg}`)
const errors = findings.filter((f) => f.level === 'ERROR').length
console.log(`\nChecked ${pages.length} page${pages.length === 1 ? '' : 's'}${whole ? ' (whole guide)' : ''}: ${errors} error${errors === 1 ? '' : 's'}, ${findings.length - errors} warning${findings.length - errors === 1 ? '' : 's'}.`)
process.exit(errors ? 1 : 0)
