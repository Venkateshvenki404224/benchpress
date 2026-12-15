# Writing and picture rules (generic)

These are the rules the first guide made this way (a hospital web app) was written to, with the product-specific parts taken out. The plan workflow turns them into the project's own `_style-guide.md`, adjusted to whatever the accepted pilot page does. `../assets/style-guide.example.md` is that guide's full version, useful as a model. **When the project's style guide and the pilot page disagree, writers copy the pilot page.**

## 1. Who you write for

People who have never used the program and are not technical: they may have basic English, be standing at a shared computer, be nervous about making a mistake in front of a customer, or read one page at most. Three tests for every page:

1. Could the least technical reader do the task with only this page open?
2. Could a busy expert do it from the **Quick version** box alone?
3. Does the page still work if the pictures do not load? (The key under each picture says everything the picture says.)

## 2. Voice

| Rule | Example |
|---|---|
| "You", present tense, active voice | "You save only once, at the end." |
| One idea per sentence; 15 words or fewer on average; no step sentence over 25 words | "Click **Save** (marker 5). Do this once." |
| One action per step | Not "Type the name and click Save." |
| Say what happens after the action | "The **Customers** screen opens." |
| Condition first | "If the screen says **No match found**, click **New**." |
| Optional steps start with "Optional:" | "Optional: in **Last name**, type the surname." |
| One name for each screen and role, everywhere | Always the same label as on the screen |
| Plain words; explain a needed term once, in the **In plain words** box | "A *token* is the queue number on the paper slip." |
| Translation-friendly: no idioms, keep "the" and "that" | "Check that the number is right." |
| Friendly in the introduction, plain in the steps, no jokes | - |

Fixed verbs: **click** (mouse), **tap** (phone pages only), **type** (text into a box), **choose** (one item from a list), **press** (a key), **go to** (another screen), **turn on / turn off** (a switch), **select / clear** (a tick box). Never "hit", "navigate", or "select" for a button.

## 3. Page anatomy

A **task page**, in this order. The five fixed `##` headings are spelled exactly (the checker looks for them):

1. `# Title`: the task in the reader's words, starting with a verb.
2. Two opening lines: "Use this page when ...". "At the end, ...".
3. `**Who:**` the role that does it, plus one line sending other roles to their own page.
4. `> **Quick version.**` the whole task as numbered clauses in one paragraph, six items or fewer, no pictures.
5. `> **In plain words.**` each new term in *italics* with one plain sentence; say which circles are markers if the app has its own numbered badges.
6. `## Before you begin` (fixed): sign in (link), what to have ready.
7. `## Steps` (fixed): numbered; over about 8 steps split into `### Part 1. ...` with the numbers running on.
8. `## What you should see` (fixed): the result, with a picture, then a `**Check yourself.**` question.
9. `## What happens next` (optional): only when the next person or screen matters.
10. `## If something goes wrong` (fixed): one block per problem; the message in **bold** exactly as on screen, then numbered fixes; no dead ends.
11. `## What to do next` (fixed): two to four links, then the guide home page.
12. Closing lines: `*The <people> in the pictures are invented. ...*` and `*Checked against <Product> on YYYY-MM-DD.*`.

Other page kinds keep the voice and picture rules but not the fixed headings: a **"Your day" tour** per role (one marked picture of the home screen, "What you do here" with a link per task), **reference** pages (tables, Q&A), a **quick card** (one printed page), **setup** pages ("What to give us / What you will see / How to check it").

## 4. Steps

1. Write the real number each time (`3.` after a picture) so numbering survives pictures and tables.
2. Say where the reader is before the first action.
3. Point at the picture inside the step: "(marker 2)", or "(marker 1 in Figure 3)" the first time.
4. Extra facts go in an indented paragraph under the step, not in the action sentence.
5. The picture comes after the block of steps it shows, never between a step and its own result.
6. Never point with "above", "below", "on the right": use the marker number.
7. Values the reader types go in code style: `` `9999908002` ``.

## 5. Words from the screen

Buttons, boxes, tabs, panels, menu items: **bold**, spelled and capitalised exactly as on screen. Messages: **bold** in a problem-block title, in quotes inside a sentence. Keys: **bold**. Typed values, IDs: code style. A term being explained: *italics*, once. Do not write "button" unless two things share a name. Copy every label from the running app or the picture's `.shot.json`, never from memory or a planning file.

## 6. Pictures

Every picture is a real screen of the running app with invented demo data. Nobody draws, edits or retouches one. Made only with `shot.mjs`.

| Rule | Detail |
|---|---|
| Markers | One filled circle colour for the whole guide (default magenta `#C2185B`) with a white number, and a thin box of the same colour around the thing it names |
| How many | 1 to 5 per picture; more means two pictures |
| Numbering | Start at 1 in every picture, in the order the text mentions them, no gaps |
| What to mark | The whole control or panel the step uses; a value, not its label; a bigger element when the target is a tiny label at the screen edge |
| Words on the picture | None. All explanation is in the text and the key |
| Framing | Desktop 1366x768 (light mode, 100%), phone 390x844; crop when a full screen makes the control tiny; full screen on "Your day" pages |
| Truth | The picture shows what the text says (the typed value, the same customer, the same ID) |
| Normal working day | No clock times at midnight, no clipped dates, no "Day 4", realistic queues; no demo-only buttons; no password; no second demo brand |

The block under every picture, always in this order:

```markdown
![Orders screen. Marker 1 is the search box. Marker 2 is the New order button.](../../images/orders/new-order-01-open.png)

*Figure 1. The Orders screen.*

| Marker | What it is |
|---|---|
| 1 | Search box: type the customer's phone number |
| 2 | **New order**: click it to start |
```

Alt text names the screen then each marker, 155 characters or fewer, never "Image of". Captions are `*Figure N. One short sentence.*`, numbered in page order. The key has exactly the picture's marker numbers. A picture without markers has alt text and a caption, no key.

Files: `docs/images/<topic>/<page-short-name>-NN-<what>.png`, lower case, hyphens; linked relatively; reused from its original folder (never copied); the spec lives at `specs/<topic>/<same-name>.json`; the `.shot.json` and `_raw/` copy are never linked.

## 7. Boxes

Markdown quotes starting with a bold label: `> **Quick version.**`, `> **In plain words.**`, `> **Tip.**` (a safe shortcut; two per page at most), `> **Important.**` (changes the result, harms nobody; before the step), `> **Warning.**` (cannot be undone, or a safety point; before the step, never after), `> **Coming soon.**` (only on the pages the CEO allows, one fixed sentence). Never two boxes on one step.

## 8. Demo data in the text

Use the invented records the plan gives your pages; the same name, phone and ID in text and pictures; copy IDs, numbers and amounts from the picture you took. Phone numbers from an invented range (the checker's `phoneAllowedPrefix`). No real person, phone or email (`name@example.com`).

## 9. What never appears

A password or sign-in secret; the names of the software underneath or developer words; "AI", "smart", "intelligent" for rule-based features; "simply", "just", "easy", "obviously"; promises about speed, security, privacy or the law; a date or "soon" for something not built; a support person's real contact details; pointing words; a step you did not see in the running app today; back-office screens the client's staff never use; planning words (UNVERIFIED, TODO, TBD, empty tick boxes). The checker's `bannedWords` list enforces the word part.

## 10. Before a writer hands in a page

1. Do every step in the running app as the page's user.
2. Open every picture; compare markers with the key and the step text.
3. Read the Quick version alone: is the whole task there?
4. Click every link; search for the banned words.
5. `node check-guide.mjs <page>` and fix every line it prints.
