export const meta = {
  name: 'guide-plan',
  description: 'User guide, plan half: research (inventory, doc patterns, personas; verified) -> PM table of contents -> CEO scope -> annotation tool + pilot page -> persona review loop -> PM plan + tickets.json -> verifier review',
  phases: [
    { title: 'Research', detail: 'Feature inventory, help-centre patterns, reader personas; a verifier checks them' },
    { title: 'Scope', detail: 'PM: features, table of contents, screenshot list' },
    { title: 'Decide', detail: 'CEO: v1 coverage, Coming soon, the pilot page' },
    { title: 'Pilot', detail: 'Screenshot annotation tool and one pilot page' },
    { title: 'Review', detail: 'Personas read the pilot; the writer revises until all accept' },
    { title: 'Plan', detail: 'Style guide, template, tickets; verifier review' },
  ],
}

// user-guide skill: plan half. Everything project-specific comes from args (the run file, see assets/run.example.json).
// Copy to <root>/tools/<slug>-plan.workflow.js and change only meta.name to '<slug>-plan' so the control room can tell runs apart.
const A = args || {}
if (!A.root || !A.product || !A.context) throw new Error('args needs root, product and context')
const ROOT = A.root
const DOCS = `${ROOT}/${A.docs || 'docs/guide-project'}`
const GUIDE = `${ROOT}/${A.guide_dir || 'docs/user-guide'}`
const IMAGES = `${ROOT}/${A.images_dir || 'docs/images'}`
const ROLES = A.roles || {}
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
    const p = attempt === 1 ? prompt : prompt + `\n\nNOTE: this is retry ${attempt}; an earlier attempt was cut off. Files from it may exist. Inspect them and continue; do not start over or duplicate work.`
    const r = await agent(p, { ...o, label: attempt === 1 ? o.label : `${o.label} (retry ${attempt})` })
    if (r) return r
    log(`${o.label}: no result on attempt ${attempt}`)
  }
  return null
}

const CTX = `PROJECT CONTEXT (shared by every agent):
Product: "${A.product}".
${A.context}

ENVIRONMENT:
${A.environment}

HARD RULES:
${(A.rules || []).map((r, i) => `${i + 1}. ${r}`).join('\n')}

THE OWNER'S REQUEST (verbatim; the source of truth for what is wanted):
${A.brief}

FOLDERS: planning documents go in ${DOCS}/ . The guide itself goes in ${GUIDE}/ (Markdown). Images go in ${IMAGES}/<topic>/ (one folder per topic, e.g. ${IMAGES}/reception/). Pages link images with relative paths.
Write in plain, direct English. Give a URL for every external fact and file:line for every code fact. Mark anything you could not confirm as UNVERIFIED. Today is ${A.today}.`

const DOC = { type: 'object', properties: { file: { type: 'string' }, summary: { type: 'string', description: 'concise summary (10-25 lines) other roles can act on' } }, required: ['file', 'summary'] }
const BRIEF = { type: 'object', properties: { file: { type: 'string' }, summary: { type: 'string', description: '8-15 line summary' }, key_points: { type: 'array', items: { type: 'string' } } }, required: ['file', 'summary', 'key_points'] }
const VERIFY = { type: 'object', properties: { verdict: { type: 'string', enum: ['sound', 'sound-with-fixes', 'unreliable'] }, corrections: { type: 'array', items: { type: 'string' } }, summary: { type: 'string' } }, required: ['verdict', 'corrections', 'summary'] }

// ---------------- Research ----------------
phase('Research')
const RESEARCH = A.research || []
const researchOut = (await parallel(RESEARCH.map(r => () => ragent(`${CTX}

ROLE: ${role('res').desc}
TASK (${r.title}): ${r.task}
Write ${DOCS}/${r.out}. Be specific and complete; this file is what the team builds on.`, opts('res', r.key, 'Research', BRIEF)).then(b => ({ key: r.key, out: r.out, ...(b || { summary: '(no result)' }) }))))).filter(Boolean)
const check = await ragent(`${CTX}

ROLE: ${role('ver').desc}
Check the research briefs ${RESEARCH.map(r => `${DOCS}/${r.out}`).join(', ')}. For the feature inventory: open the running app as several demo users (Playwright) and the code, and correct any screen or status that is wrong or missing (WORKS / PARTIAL / NOT BUILT). For the doc patterns: check that the URLs exist and the patterns are described correctly. For the personas: check they are realistic for ${A.reader_setting || "the client organisation"} and each has a usable comprehension test. Fix the files in place and list your corrections.`, opts('ver', 'research check', 'Research', VERIFY))
const briefs = researchOut.map(x => `### ${x.key} (${DOCS}/${x.out})\n${x.summary}`).join('\n\n') + (check ? `\n\nVerifier (${check.verdict}): ${check.summary}` : '')

// ---------------- Scope ----------------
phase('Scope')
const scope = await ragent(`${CTX}

ROLE: ${role('pm').desc}
Research (read the files for detail):
${briefs}

TASK: write ${DOCS}/10-scope.md:
1. The features we have: every module and screen from the inventory, grouped by who uses it, with status (works / partial / not built) and evidence.
2. THE TABLE OF CONTENTS of the complete guide, as a Markdown TABLE: # | Part | Page title (a task the reader wants to do, e.g. "Register a new patient") | File (${GUIDE.replace(ROOT + '/', '')}/<part>/<page>.md) | Reader persona(s) | What the reader can do after reading | Screenshots needed (count) | Feature status | Estimated hours. Cover A to Z: getting started (what ${A.product} is, signing in, the screen layout, who sees what), every role's daily tasks, prints and exports, the managers' views, the client admin's setup tasks, troubleshooting, FAQ, glossary.
3. THE SCREENSHOT LIST as a table: shot id | page | demo user | screen/URL and the state it needs (which reset; any data the step creates) | what the numbered markers point at (1, 2, 3...) | image file (${IMAGES.replace(ROOT + '/', '')}/<topic>/<name>.png).
4. Which pages need data-changing steps (registering, signing, dispensing) and how to keep screenshots clean when writers work in parallel.
5. Open questions for the owner (with a default each).`, opts('pm', 'scope and contents', 'Scope', DOC))

// ---------------- Decide ----------------
phase('Decide')
const ceo = await ragent(`${CTX}

ROLE: ${role('ceo').desc}
Read ${DOCS}/10-scope.md and the research in ${DOCS}/research/. PM summary:
${scope ? scope.summary : '(read the file)'}
${A.ceo_extra_reading ? 'Also read: ' + A.ceo_extra_reading : ''}

TASK: write ${DOCS}/20-ceo-decision.md:
1. What version 1 of the guide covers, page by page (IDs from the table of contents): IN, COMING SOON (named with one line, no steps), or OUT, with the reason. Decide how to treat modules that are built but still have open defects, and features that are only planned.
2. THE PILOT PAGE: the one page written first and reviewed by the personas. Pick a common, stable, data-changing daily task for the most important non-technical reader (default: ${A.pilot_default || 'the most common first task of the main daily user'}), and say why.
3. Success criteria for the whole guide (the done gate): numbered and checkable (e.g. every page has real annotated screenshots whose numbers match the text; every persona accepts the pages for their role; the verifier finds no step that does not match the app; every image link resolves; no developer word; no password).
4. Tone and promise: what the guide may and may not claim about the product.
5. Which demo state the screenshots use, so every page looks like one organisation on one normal working day.`, opts('ceo', 'decision', 'Decide', DOC))

// ---------------- Pilot ----------------
phase('Pilot')
const TOOL = { type: 'object', properties: { tool_dir: { type: 'string' }, usage: { type: 'string', description: 'exact command and the shot-spec format writers use; how markers are placed; where images land' }, sample_image: { type: 'string' }, summary: { type: 'string' } }, required: ['tool_dir', 'usage', 'sample_image', 'summary'] }
const tool = await ragent(`${CTX}

ROLE: ${role('shots').desc}
Read ${DOCS}/20-ceo-decision.md (demo state, pilot page) and the screenshot list in ${DOCS}/10-scope.md §3, and the annotation patterns in ${DOCS}/research/02-doc-patterns.md.

TASK: build the screenshot annotation tool in ${ROOT}/qa/e2e/docshots/ (Node + Playwright, using the node_modules already in ${ROOT}/qa/e2e/):
- Input: a JSON shot spec (one file per page or per shot): demo user, viewport (default 1366x768; 390x844 for phone), steps (goto, click, fill, select, press, wait for text), then markers: [{n, target (CSS selector, or role+name, or visible text), label (for the alt text), shape: "circle" | "box" | "circle+box"}], optional crop to an element or region, output path ${IMAGES.replace(ROOT + '/', '')}/<topic>/<name>.png.
- Sign in through /login with the password from env BC_DEMO_PASSWORD (never print it). Reuse a saved session per user for speed if you like.
- Draw the markers ON the page just before the screenshot (injected overlay positioned from each element's bounding box: a filled numbered circle in a strong accent colour with white digits, about 26 px, near the element's top-left, plus an optional 2 px rounded outline box around it), then remove the overlay. Markers must never cover the text they point at; nudge them outside the element when needed. Hide the blinking caret and any toast that is not part of the step.
- Fail loudly when a target is not found (no silent screenshots without markers).
- Also write ${ROOT}/qa/e2e/docshots/README.md (how writers use it) and one sample spec plus its image for the pilot page's first screen, set up in the demo state the CEO chose (you are the only role allowed to reset the demo; reset now if the bench is not in that state).
Check the sample image yourself (open it with the Read tool) before you report.`, opts('shots', 'annotation tool', 'Pilot', TOOL))

const pilotPrompt = (extra) => `${CTX}

ROLE: ${role('tw1').desc} You are writing THE PILOT PAGE: the pattern every other page will copy.
Read ${DOCS}/20-ceo-decision.md (§2 says which page), ${DOCS}/10-scope.md, ${DOCS}/research/02-doc-patterns.md and ${DOCS}/research/03-reader-personas.md.
Screenshot tool: ${tool ? tool.usage : `see ${ROOT}/qa/e2e/docshots/README.md`}

TASK: write the pilot page in ${GUIDE}/ at the path the table of contents gives, with its images in ${IMAGES}/<topic>/:
- Do the task yourself in the running app as the right demo user (Playwright), creating your own invented test record where the task changes data.
- Page anatomy from the research: what this page helps you do and who it is for; before you start; the steps (one action per step, button words in bold exactly as on screen); a screenshot after every screen change, with numbered markers and a short numbered key right under each image ("1 Search box: type the patient's mobile number"); what you see when it worked; common problems and what to do; related pages.
- Simple words for ${A.primary_reader || 'the least technical reader'}. No developer words. Every image has alt text.
- Open every image you made with the Read tool and check the numbers sit on the right things and match the text.
${extra || ''}`

let pilot = await ragent(pilotPrompt(''), opts('tw1', 'pilot page', 'Pilot', DOC))

// ---------------- Persona review loop ----------------
const PERSONAS = (A.personas || []).map(p => typeof p === 'string' ? { key: p, who: p } : p)
if (!PERSONAS.length) throw new Error('args.personas is required: [{key, who}] matching the persona cards')
const VERDICT = { type: 'object', properties: {
  persona: { type: 'string' }, accept: { type: 'boolean' },
  scores: { type: 'object', properties: { understood: { type: 'number' }, could_follow_steps: { type: 'number' }, screenshots_helped: { type: 'number' }, found_what_i_needed: { type: 'number' } }, required: ['understood', 'could_follow_steps', 'screenshots_helped', 'found_what_i_needed'], description: '1 (no) to 5 (fully)' },
  comprehension: { type: 'string', description: 'your answers to your comprehension test, in your own words' },
  confusing: { type: 'array', items: { type: 'string' }, description: 'exact sentence, step or image number that confused you, and why' },
  must_change: { type: 'array', items: { type: 'string' } }, nice_to_have: { type: 'array', items: { type: 'string' } },
}, required: ['persona', 'accept', 'scores', 'comprehension', 'confusing', 'must_change', 'nice_to_have'] }

phase('Review')
const rounds = []
let accepted = false
for (let round = 1; round <= 3 && !accepted; round++) {
  const verdicts = (await parallel(PERSONAS.map(p => () => ragent(`You are a reader persona, not a writer. Read your persona card for "${p.key}" in ${DOCS}/research/03-reader-personas.md and BE that person: ${p.who}, ${A.reader_setting || 'at an organisation that has just bought the product'}. You have never seen the app.
Read the pilot page of the user guide (${pilot ? pilot.file : `the page named in ${DOCS}/20-ceo-decision.md §2, under ${GUIDE}/`}) the way you really would, and open EVERY image it links with the Read tool (they are in ${IMAGES}/).
Then: answer the comprehension test from your persona card in your own words; say where you got lost (quote the exact sentence or image number); judge whether you could do this task tomorrow from this page alone (or, if it is not your task, whether this style of page would work for your own daily tasks). Accept only if the page is clear enough for you; do not be polite. Round ${round}.`, { ...opts('persona', `${p.key} r${round}`, 'Review', VERDICT) })))).filter(Boolean)
  const nAccept = verdicts.filter(v => v.accept).length
  rounds.push({ round, accept: nAccept, of: verdicts.length, verdicts })
  log(`Persona review round ${round}: ${nAccept}/${verdicts.length} accept`)
  accepted = verdicts.length === PERSONAS.length && nAccept === verdicts.length
  const revise = `PERSONA REVIEW ROUND ${round} (${nAccept}/${verdicts.length} accepted). First append this round to ${DOCS}/25-persona-review.md as a table (persona | accept | the four scores | top issues) followed by each persona's must-change list. ${accepted ? 'Everyone accepted: apply only the nice-to-have items that make the page clearer, re-check the images, and stop.' : 'Then revise the pilot page (and retake or re-mark images where a persona was confused by one) so that every must-change item is fixed. Keep what readers liked.'}
VERDICTS:
${JSON.stringify(verdicts, null, 1)}`
  pilot = (await ragent(pilotPrompt(revise), opts('tw1', `pilot revision r${round}`, 'Review', DOC))) || pilot
}
if (!accepted) log('Personas did not all accept after 3 rounds: the owner sees the remaining objections at the gate')

// ---------------- Plan ----------------
phase('Plan')
const owners = Object.keys(ROLES).filter(k => ROLES[k].builder).join(', ')
const plan = await ragent(`${CTX}

ROLE: ${role('pm').desc} Consolidate everything into the plan the writers follow without re-planning.
Inputs: ${DOCS}/10-scope.md, 20-ceo-decision.md, 25-persona-review.md, research in ${DOCS}/research/, the accepted pilot page (${pilot ? pilot.file : 'see 20 §2'}) and the screenshot tool (${ROOT}/qa/e2e/docshots/README.md).
Persona outcome: ${rounds.map(r => `round ${r.round}: ${r.accept}/${r.of}`).join('; ')}${accepted ? ' (all accepted)' : ' (NOT all accepted: say what is still open)'}.

TASK 1: write ${GUIDE}/_style-guide.md (the rules every writer follows, taken from the accepted pilot: voice, page anatomy, step format, how UI words are written, marker colours and placement, the numbered key under each image, alt text, image naming, admonitions such as Tip / Important, what never appears) and ${GUIDE}/_template.md (a copy-ready page skeleton).
TASK 2: write ${GUIDE}/README.md: the guide's home page for the client (what ${A.product} is in 3 lines, how to use this guide, "find your role" table linking each role's pages, the full table of contents as a table with links).
TASK 3: write ${DOCS}/40-plan.md: §1 decisions log; §2 the final table of contents (IN pages only, plus COMING SOON lines); §3 the screenshot list per page; §4 demo-state rules (which reset, who runs it and when, how writers create their own invented test records for data-changing steps, the order that keeps screenshots clean); §5 rules for writers (the hard rules plus the style guide); §6 file ownership: each writer owns whole parts of the guide and the matching image folders, so two writers never edit one file; ${ROOT}/qa/e2e/docshots/ is owned by shots; §7 the done gate (from the CEO); §8 the tickets.
TASK 4: write the tickets to ${DOCS}/tickets.json: an array of {"id": "G-01", "title": "...", "owner": "<one of: ${owners}>", "depends_on": [], "hours": 2, "phase": "Build", "acceptance": ["checkable line", ...], "files": ["pages and image folders this ticket owns"], "stretch": false, "gate": false}. One ticket per part or per 2-4 related pages; spread the pages evenly over tw1, tw2, tw3 and tw4 so they run in parallel (each role runs one ticket at a time); shots owns tool fixes, any reset the writers need (as tickets they depend on), and exactly one ticket with "gate": true: the final check of the whole guide (every image link resolves, markers match keys, no password or developer word, the guide README links every page). Every depends_on id must exist.
Also write ${DOCS}/README.md indexing the planning documents.`, opts('pm', 'plan', 'Plan', DOC))

const review = await ragent(`${CTX}

ROLE: ${role('ver').desc} Review ${DOCS}/40-plan.md, ${DOCS}/tickets.json, ${GUIDE}/_style-guide.md, ${GUIDE}/README.md and the pilot page against 10, 20, 25 and the running app. Try to break them:
- a page planned as IN for a feature that does not work (open it in the app), or a working feature with no page;
- pilot steps or screenshots that do not match the app, marker numbers that do not match the key, broken image links;
- tickets: missing dependencies, two tickets owning the same file or image folder, owners that are not builders (${owners}), a tickets.json that disagrees with §8, more than one gate ticket, hours that do not add up;
- demo-state rules that would let one writer's data spoil another writer's screenshots;
- any password, real person or developer word.
Fix confirmed defects directly (bump the plan version, changelog at its end). Write ${DOCS}/41-plan-review.md with every finding: fixed, or rejected with the reason.`,
  opts('ver', 'plan review', 'Plan', { type: 'object', properties: { summary: { type: 'string' }, confirmed_fixed: { type: 'array', items: { type: 'string' } }, open_risks: { type: 'array', items: { type: 'string' } } }, required: ['summary', 'confirmed_fixed', 'open_risks'] }))

return {
  research: researchOut.map(x => ({ key: x.key, summary: x.summary })), research_check: check && { verdict: check.verdict, corrections: check.corrections },
  scope: scope && scope.summary, ceo: ceo && ceo.summary, tool: tool && { dir: tool.tool_dir, sample: tool.sample_image, summary: tool.summary },
  pilot: pilot && { file: pilot.file, summary: pilot.summary },
  persona_rounds: rounds.map(r => ({ round: r.round, accept: r.accept, of: r.of, objections: r.verdicts.filter(v => !v.accept).map(v => ({ persona: v.persona, must_change: v.must_change })) })),
  all_accepted: accepted, plan: plan && plan.summary, review,
}
