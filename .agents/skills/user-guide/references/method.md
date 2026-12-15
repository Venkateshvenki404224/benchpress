# The method, and why each step exists

## The shape

```
research (inventory · doc patterns · personas) ─► verifier corrects them
   ─► PM: features, table of contents (a table), screenshot list
   ─► CEO: v1 scope (IN / COMING SOON / OUT), the pilot page, done gate, demo state
   ─► screenshots role: the annotation tool for this app + a sample
   ─► writer: ONE pilot page, done in the running app
   ─► personas read it (each answers a comprehension test) ─► writer revises ─► up to 3 rounds, all must accept
   ─► PM: style guide + template from the accepted pilot, guide home page, plan, tickets ─► verifier fixes the plan
   ═► OWNER GATE
   ─► writers in parallel (one per role/lane, each owns whole parts + their image folders)
   ─► QA: persona per role · 2 fact-checkers in the app · design review · script gate
   ─► fixes ─► final gate ─► PM report ─► CEO sign-off ─► (publish)
```

## Why one pilot page first

Everything about a guide's quality is decided by its page pattern: how a step is written, what goes in the key, where warnings sit, how much the reader is told up front. Writing 70 pages before anyone has read one means 70 rewrites. On the first guide (a hospital app) the pilot ("Register a new patient") went 3 of 5 accepted → 5 of 5 after one revision; the readers asked for one Save step, a plain meaning of "token" and "check-in", a Quick version box for skimmers, and a readable picture. Those four changes then held for all 73 pages.

Pick a pilot that is a common daily task, changes data (so it shows the whole step/result/problem pattern), belongs to the least technical important reader, and is stable in the app.

## Personas

One card per reader role with: background; computer, phone and language comfort; device; what they need from the guide; what confuses them; **a comprehension test** of 4-5 questions with a pass mark (for example "Which button do you click to save, and how many times?"). The persona agent must answer its test in its own words and quote where it got lost; "accept" means it could do the task tomorrow from the page alone. Personas are told not to be polite.

## Who does what

| Role | Model (lean default) | Job |
|---|---|---|
| PM | fable | scope and table of contents, style guide, plan, tickets, report |
| CEO | opus | v1 coverage, pilot choice, done gate, claims, sign-off |
| Verifier | opus | corrects research, reviews the plan, fact-checks pages in the app |
| Researchers | sonnet | inventory, doc patterns, personas |
| Personas | sonnet | read and judge, never write |
| Screenshots (gate role) | sonnet | tool, resets, staging, checker, final gate; the only role that resets the demo |
| Writers (2-4) | sonnet | pages + their own pictures, each owns whole parts |
| UI/UX | sonnet | consistency review |

## Demo state

Every picture shows one organisation on one normal working day. The screenshots role resets once, stages invented records per writer lane (so lanes never touch each other's data), and writes them into a staging note. Data-changing specs are marked `changesData` and run once per reset. A second demo state (another module, another brand) is a separate reset ticket that runs after the first group of pictures.

## The done gate (example from the hospital guide, adapt)

Every planned page exists; the checker reports 0 errors (links, images, alt text, captions, numbered keys matching each picture's markers, fixed headings, closing line, banned words, invented phone numbers, orphan images, README links every page, no password); every persona accepts its role's pages; the fact-checkers find no step that differs from the app; COMING SOON appears only where the CEO allowed it; pictures look like a normal working day.
