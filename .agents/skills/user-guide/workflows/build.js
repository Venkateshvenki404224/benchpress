export const meta = {
  name: 'guide-build',
  description: 'User guide, build half: writers by ticket (one agent per role, parallel) -> close-out -> persona review per role + verifier fact-check + design review + gate check -> fixes -> final gate -> PM report -> CEO sign-off',
  phases: [
    { title: 'Build', detail: 'Writers write their parts with annotated screenshots; shots owns the tool and the demo state' },
    { title: 'QA', detail: 'Close-out, personas per role, verifier fact-check, design review, gate check' },
    { title: 'Fix', detail: 'Writers fix what readers and the verifier found' },
    { title: 'Demo', detail: 'Final gate, PM report, CEO sign-off' },
  ],
}

// user-guide skill: build half. args = the run file + tickets (from <docs>/tickets.json).
// Copy to <root>/tools/<slug>-build.workflow.js and change only meta.name to '<slug>-build'.
const A = args || {}
if (!A.root || !A.product || !A.context) throw new Error('args needs root, product and context')
if (!Array.isArray(A.tickets) || !A.tickets.length) throw new Error('args.tickets is missing')
const ROOT = A.root
const DOCS = `${ROOT}/${A.docs || 'docs/guide-project'}`
const GUIDE = `${ROOT}/${A.guide_dir || 'docs/user-guide'}`
const IMAGES = `${ROOT}/${A.images_dir || 'docs/images'}`
const ROLES = A.roles || {}
const TICKETS = A.tickets
const role = k => ROLES[k] || { label: k, desc: k }
const opts = (k, task, phase, schema) => {
  const r = role(k)
  const o = { label: `${r.label} · ${task}`, phase, schema }
  if (r.model) o.model = r.model
  if (r.effort) o.effort = r.effort
  return o
}
async function ragent(prompt, o) {
  for (let attempt = 1; attempt <= 3; attempt++) {
    const p = attempt === 1 ? prompt : prompt + `\n\nNOTE: this is retry ${attempt}; an earlier attempt was cut off. Files from it may exist. Inspect the current state first and continue from it; do not start over or duplicate work.`
    const r = await agent(p, { ...o, label: attempt === 1 ? o.label : `${o.label} (retry ${attempt})` })
    if (r) return r
    log(`${o.label}: no result on attempt ${attempt}`)
  }
  return null
}
const GATE_ROLE = A.gate_role || 'shots'
const BUILDERS = Object.keys(ROLES).filter(k => ROLES[k].builder)

const CTX = `PROJECT: "${A.product}" USER GUIDE. We are WRITING the guide now. Everything is planned and the pilot page was accepted by the reader personas: follow the plan and the pilot pattern, do not re-plan.
${A.context}

READ FIRST (source of truth, in this order):
- ${DOCS}/40-plan.md (your ticket in §8; table of contents §2; screenshot list §3; demo-state rules §4; rules for writers §5; file ownership §6; done gate §7) and ${DOCS}/41-plan-review.md (fixes already applied).
- ${GUIDE}/_style-guide.md and ${GUIDE}/_template.md (how every page looks), the accepted pilot page (named in ${DOCS}/20-ceo-decision.md §2; copy its pattern exactly), ${DOCS}/25-persona-review.md (what readers liked and disliked), ${DOCS}/research/03-reader-personas.md (who reads your pages).
- ${DOCS}/20-ceo-decision.md (what is IN, COMING SOON, OUT).
- Screenshot tool: ${ROOT}/qa/e2e/docshots/README.md. Images go in ${IMAGES}/<topic>/ ; pages link them with relative paths.
- ${DOCS}/build-log.md (what others finished) and ${DOCS}/build-messages.md (requests between roles; do the ones addressed to you).

ENVIRONMENT:
${A.environment}

HARD RULES:
${(A.rules || []).map(r => `- ${r}`).join('\n')}
- Work only on the pages and image folders your ticket owns (plan §6). Need a change elsewhere (a link in the guide README, a tool fix)? Log a request in build-messages.md; ${role(GATE_ROLE).label} owns the tool and the guide README links.
- Do every task yourself in the running app as the right demo user before you write it. Write what the screen really says.
- Open every image you make with the Read tool and check that each numbered marker sits on the right thing and matches the numbered key under the image.
- Never touch git, never edit app/ code, never run a reset unless you are ${role(GATE_ROLE).label}. Never print the demo password.
- Status: "done" = every acceptance line checked; "partial" / "blocked" with the reason. Honest partial beats a false done.
- When finished, append one line to ${DOCS}/build-log.md: "<ticket> <status> — <one line>".
- Today is ${A.today}.`

const RESULT = {
  type: 'object',
  properties: {
    ticket: { type: 'string' }, status: { type: 'string', enum: ['done', 'built', 'partial', 'blocked'] },
    summary: { type: 'string', description: 'pages written, screenshots taken, how you checked them (5-12 lines)' },
    files: { type: 'array', items: { type: 'string' } },
    open_lines: { type: 'array', items: { type: 'string' } },
    handoff_notes: { type: 'string' },
  },
  required: ['ticket', 'status', 'summary', 'files', 'open_lines', 'handoff_notes'],
}

// ---------------- Build: dependency scheduler, one agent per role at a time ----------------
phase('Build')
const GATE_TICKET = TICKETS.find(t => t.gate)
const CORE = TICKETS.filter(t => !t.stretch && !t.gate)
const STRETCH = TICKETS.filter(t => t.stretch)
const ids = new Set(TICKETS.map(t => t.id))
const results = {}
const roleBusy = {}
const running = new Map()
let pending = [...CORE, ...STRETCH]
let stretchDecision = null
const depNotes = t => (t.depends_on || []).map(d => results[d] ? `${d} [${results[d].status}]: ${results[d].summary}\n  handoff: ${results[d].handoff_notes}` : `${d}: not run`).join('\n')
function stretchOpen() {
  if (stretchDecision !== null) return stretchDecision
  if (!CORE.every(t => results[t.id])) return false
  stretchDecision = CORE.every(t => ['done', 'built'].includes(results[t.id].status))
  log(stretchDecision ? 'All core pages done: stretch tickets open' : 'Some core tickets partial/blocked: stretch stays closed')
  return stretchDecision
}
function start(t) {
  roleBusy[t.owner] = true
  pending = pending.filter(x => x.id !== t.id)
  const p = ragent(`${CTX}

YOUR ROLE: ${role(t.owner).desc}

YOUR TICKET: ${t.id} "${t.title}" (${t.hours} h estimate). Its full text (pages, image folders, acceptance lines) is the entry with this id in ${DOCS}/tickets.json and in ${DOCS}/40-plan.md §8: read it first and meet every acceptance line.
${JSON.stringify(t, null, 1)}

DEPENDENCIES:
${(t.depends_on || []).length ? depNotes(t) : 'none'}`, opts(t.owner, `${t.id} ${t.title}`.slice(0, 60), 'Build', RESULT)).then(r => {
    results[t.id] = r || { ticket: t.id, status: 'blocked', summary: 'agent failed three times', files: [], open_lines: [], handoff_notes: '' }
    log(`${t.id} ${results[t.id].status}`)
    roleBusy[t.owner] = false
    running.delete(t.id)
    return t.id
  })
  running.set(t.id, p)
}
while (pending.length || running.size) {
  for (const t of [...pending]) {
    if (roleBusy[t.owner]) continue
    if (!(t.depends_on || []).every(d => results[d] || !ids.has(d) || (GATE_TICKET && d === GATE_TICKET.id))) continue
    if (t.stretch && !stretchOpen()) continue
    start(t)
  }
  if (!running.size) { if (pending.length) log(`Not started: ${pending.map(t => t.id).join(', ')}`); break }
  await Promise.race([...running.values()])
}
const statusLine = () => TICKETS.filter(t => !t.gate).map(t => `${t.id} ${results[t.id] ? results[t.id].status : 'not run'}`).join(', ')
log(`Writing done: ${statusLine()}`)

// ---------------- QA ----------------
phase('QA')
const open = {}
for (const t of TICKETS) { const r = results[t.id]; if (r && r.status !== 'done') (open[t.owner] = open[t.owner] || []).push({ id: t.id, title: t.title, status: r.status, open_lines: r.open_lines }) }
await parallel(Object.keys(open).map(o => () => ragent(`${CTX}\n\nYOUR ROLE: ${role(o).desc}\n\nClose-out. Every ticket has run (${statusLine()}). Finish these tickets of yours (their open lines below), check them, append the outcome to build-log.md.\n${JSON.stringify(open[o], null, 1)}`, opts(o, 'close-out', 'QA'))))

const DEFECTS = { type: 'object', properties: {
  report_file: { type: 'string' }, summary: { type: 'string' },
  defects: { type: 'array', items: { type: 'object', properties: {
    id: { type: 'string' }, severity: { type: 'string', enum: ['blocker', 'major', 'minor'] },
    owner: { type: 'string', enum: BUILDERS }, page: { type: 'string' }, title: { type: 'string' },
    detail: { type: 'string', description: 'exact sentence/step/image number, what is wrong, what it should be' },
  }, required: ['id', 'severity', 'owner', 'page', 'title', 'detail'] } },
}, required: ['report_file', 'summary', 'defects'] }
const OWNERS = `Owners: ${BUILDERS.map(k => `${k} = ${role(k).name || k}`).join('; ')}. Each page's owner is in ${DOCS}/40-plan.md §6 and tickets (${DOCS}/tickets.json). Image-tool problems and guide README links belong to ${GATE_ROLE}.`
const PERSONAS = (A.personas || []).map(p => typeof p === 'string' ? p : p.key)

async function qaRound(round) {
  const personaRuns = PERSONAS.map(p => () => ragent(`You are a reader persona, not a writer. Read your card "${p}" in ${DOCS}/research/03-reader-personas.md and BE that person, ${A.reader_setting || 'at an organisation that has just bought the product'}. You have never used it.
Start at the guide's home page ${GUIDE}/README.md, find YOUR pages the way you really would (the "find your role" table), read them and the getting-started pages, and open EVERY image they link with the Read tool. For each page: could you do this task tomorrow from this page alone? Where did you get lost (quote the sentence or image number)? Is anything you need missing from the guide? Write ${DOCS}/qa/round-${round}-persona-${p}.md and report every real problem as a defect (minor = wording; major = you could not complete the task or an image misleads; blocker = wrong or dangerous instruction). ${OWNERS}`, opts('persona', `${p} r${round}`, 'QA', DEFECTS)))
  const half = Math.ceil(TICKETS.length / 2)
  const verRuns = [0, 1].map(i => () => ragent(`${CTX}\n\nYOUR ROLE: ${role('ver').desc}\nQA round ${round}, fact-check part ${i + 1} of 2: the pages owned by tickets ${TICKETS.slice(i * half, (i + 1) * half).map(t => t.id).join(', ')} (see tickets.json for their files). For every page, follow the steps yourself in the running app as the named demo user (Playwright) and check: each step matches the screen (button words, order, results); each screenshot is real, current and its markers match the key; nothing claims a feature the CEO marked COMING SOON or OUT; no developer word, password, real person; links and image paths resolve. Write ${DOCS}/qa/round-${round}-factcheck-${i + 1}.md. Report only problems you confirmed. ${OWNERS}`, opts('ver', `fact-check ${i + 1} r${round}`, 'QA', DEFECTS)))
  const uxRun = () => ragent(`${CTX}\n\nYOUR ROLE: ${role('ux').desc}\nQA round ${round}: review the whole guide in ${GUIDE}/ and ${IMAGES}/ for consistency and neatness: every page follows ${GUIDE}/_style-guide.md and the pilot pattern; headings, step numbering, bold button words, Tip/Important boxes, image sizes, marker style and the key under each image look the same everywhere; nothing is cluttered. Write ${DOCS}/qa/round-${round}-design.md with at most 15 fixes ordered by what a reader notices first. ${OWNERS}`, opts('ux', `design review r${round}`, 'QA', DEFECTS))
  const gateRun = () => ragent(`${CTX}\n\nYOUR ROLE: ${role(GATE_ROLE).desc}\nQA round ${round}: run the done gate (${DOCS}/40-plan.md §7)${GATE_TICKET ? ` as ticket ${GATE_TICKET.id}:\n${JSON.stringify(GATE_TICKET, null, 1)}` : ''}. Write a small checker script (e.g. ${ROOT}/qa/e2e/docshots/check-guide.mjs) that checks every Markdown link and image path in ${GUIDE}/, that every image has alt text and a numbered key, that no page contains a developer word from the rules or a password-like string, and that ${GUIDE}/README.md links every page. Run it, fix what is yours (README links, tool), and write ${DOCS}/51-gate-results.md (each gate point: pass/fail + evidence). Report other owners' failures as defects. ${OWNERS}`, opts(GATE_ROLE, `gate r${round}`, 'QA', DEFECTS))
  const res = (await parallel([...personaRuns, ...verRuns, uxRun, gateRun])).filter(Boolean)
  return res.flatMap(r => r.defects || [])
}

let lastDefects = []
const fixLog = []
for (let round = 1; round <= Math.max(1, A.fix_rounds || 1); round++) {
  const defects = await qaRound(round)
  lastDefects = defects
  const byOwner = {}
  for (const d of defects) (byOwner[d.owner] = byOwner[d.owner] || []).push(d)
  log(`QA round ${round}: ${defects.length} defects (${defects.filter(d => d.severity !== 'minor').length} blocker/major): ${Object.entries(byOwner).map(([o, ds]) => `${o} ${ds.length}`).join(', ')}`)
  if (!defects.length) break
  phase('Fix')
  const FIXED = { type: 'object', properties: { fixes: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, outcome: { type: 'string', enum: ['fixed', 'not-reproduced', 'not-fixed'] }, note: { type: 'string' } }, required: ['id', 'outcome', 'note'] } } }, required: ['fixes'] }
  const fixed = await parallel(Object.keys(byOwner).map(o => () => ragent(`${CTX}\n\nYOUR ROLE: ${role(o).desc}\nFix round ${round}. Readers, the verifier, the designer and the gate found these problems in your pages. Check each one; fix real ones properly (retake and re-mark images where needed); mark ones that are not real with the evidence. Re-open every image you changed. Append each outcome to ${DOCS}/54-fixes.md.\n\nDEFECTS:\n${JSON.stringify(byOwner[o], null, 1)}`, opts(o, `fixes r${round}`, 'Fix', FIXED))))
  fixLog.push(...fixed.filter(Boolean).flatMap(f => f.fixes))
  if (!defects.some(d => d.severity !== 'minor')) break
  phase('QA')
}

// ---------------- Demo: final gate, report, sign-off ----------------
phase('Demo')
const finalGate = await ragent(`${CTX}\n\nYOUR ROLE: ${role(GATE_ROLE).desc}\nFinal gate. Fixes are in (${DOCS}/54-fixes.md). Re-run the done gate checker and every gate point in ${DOCS}/40-plan.md §7, fix what is yours, and add a "Final run" section to ${DOCS}/51-gate-results.md. Leave the demo in the state the CEO chose for screenshots. Report remaining failures honestly as defects.`, opts(GATE_ROLE, 'final gate', 'Demo', DEFECTS))

const report = await ragent(`${CTX}\n\nYOUR ROLE: ${role('pm').desc}\nWrite ${DOCS}/60-build-report.md for the founder (plain English, short): the guide's contents with a status per page and the number of annotated screenshots, how it was checked (persona verdicts per role, fact-check, design review, gate: ${DOCS}/qa/, 51, 54), what is COMING SOON or left out and why, known gaps, and how to keep the guide current when the app changes (re-run the docshots specs). Make sure ${DOCS}/README.md indexes all planning documents and ${GUIDE}/README.md links every page.\n\nTickets: ${statusLine()}\nFixes: ${fixLog.map(f => `${f.id} ${f.outcome}`).join(', ')}\nFinal gate: ${finalGate ? finalGate.summary : 'final gate agent failed'}`, opts('pm', 'build report', 'Demo'))

const signoff = A.signoff === false ? null : await ragent(`${CTX}\n\nYOUR ROLE: ${role('ceo').desc}\nRead ${DOCS}/60-build-report.md and 51-gate-results.md, then read the guide as the client would: start at ${GUIDE}/README.md, read the getting-started part and at least one full page for every role, and open their images. Would you hand this to a client that just paid for ${A.product}? Write ${DOCS}/61-ceo-signoff.md: go / go-with-caveats / no-go, the 3 best things about the guide, the 3 weakest spots and what to do about each, and what must be true before it goes to a client.`, opts('ceo', 'sign-off', 'Demo'))

return { tickets: statusLine(), defects_last_round: lastDefects.length, fixes: fixLog.length, final_gate: finalGate ? finalGate.summary : null, final_defects: finalGate ? finalGate.defects : null, report, signoff }
