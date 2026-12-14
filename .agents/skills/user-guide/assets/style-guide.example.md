# Style guide for a hospital app's user guide (worked example)

> Example from a real guide, with the product, hospital and people renamed. `<Product>` is the product's name; `<Hospital>` is the invented demo hospital.

For writers and the screenshots role. This file is not part of the guide the client reads. Files that start with `_` are removed before handover.

The rules come from the pilot page, [Register a new patient](02-reception/register-a-new-patient.md). Five reader personas (receptionist, nurse, doctor, owner, admin) accepted it in round 2 (`../guide-project/25-persona-review.md`). **When this file and the pilot page disagree, copy the pilot page and tell the PM.** A copy-ready skeleton is in [_template.md](_template.md).

## 1. Who you write for

Hospital staff who have never used the program: a receptionist with basic English, a nurse standing at a ward computer, a doctor who reads one page at most, a lab technician, a pharmacist with a queue, an owner on a phone, and the hospital's own administrator. Assume the reader is nervous about making a mistake in front of a patient.

Three tests for every page:

1. Could the receptionist do the task with only this page open?
2. Could the doctor do it from the **Quick version** box alone?
3. Does the page still work if the pictures do not load? (The key under each picture must say everything the picture says.)

## 2. Voice

| Rule | Example |
|---|---|
| Say "you". Use the present tense and the active voice | "You save only once, at the end." |
| One idea per sentence. Aim for 15 words or fewer on average. No step sentence is longer than 25 words | "Click **Save patient** (marker 5). Do this once." |
| One action per step | Not "Type the name and click Save." |
| Say what happens after the action | "The **Reception** screen opens." |
| State a condition first | "If the screen says **No patient found**, click **Register new patient**." |
| Start an optional step with "Optional:" | "Optional: in **Last name**, type the surname." |
| One name for each screen and each role, everywhere | Always "Receptionist", always the **Reception** screen |
| Plain words. Explain a needed term the first time, in the **In plain words** box | "A *token* is the queue number on the paper slip." |
| Write so the page can be translated: no idioms, keep "the" and "that" | "Check that the number is right." |
| Friendly in the introduction, plain in the steps. No jokes | - |

Say "the computer" or "the screen" for the program when you need a subject. Say "<Product>" for the product. Say "your hospital administrator" for the person who manages <Product> at the hospital, and "your support contact (see the first page of this guide)" for help from outside the hospital.

### Fixed verbs

| Verb | Use it for |
|---|---|
| **click** | A mouse action on a computer. All pages except the owner's phone pages |
| **tap** | The owner's phone pages (Part 8) only |
| **type** | Text or a number in a box |
| **choose** | Picking one item from a list |
| **press** | A key on the keyboard: "press **Enter**", "press the **Alt** key and the **N** key together" |
| **go to** | Moving to another screen |
| **turn on / turn off** | A switch |
| **select / clear** | A tick box |

Do not mix them. Do not write "hit", "select" for a button, or "navigate".

### Screen names (use exactly these)

Reception, Vitals (nurse), My queue (doctor), Visit, Lab worklist, Result entry, Pharmacy, Dispense, Beds, Day end, Daily briefing, EMR (the visit board), Reminders, Patient record, Trend. Copy the label from the running app if it differs, and tell the PM.

The side menu names some screens by the job, not by the screen title: the menu item **Nurse** opens **Vitals**, **Doctor** opens **My queue**, **Lab** opens **Lab worklist**, **Owner** opens **Day end**. In a step, name the menu item the reader clicks, then the screen that opens: "Click **Nurse** in the menu on the left. The **Vitals** screen opens." The side menu has no visible heading; call it "the menu on the left" (on a phone, "the menu").

Say "counter", "station" or "room" for the place a person works. Do not use the word "desk" (it is on the banned list in section 9).

## 3. Page anatomy

Every **task page** has these parts, in this order. The five `##` headings marked "fixed" must be spelled exactly so; a script checks them.

| # | Part | Rule |
|---|---|---|
| 1 | `# Title` | The task in the reader's words, starting with a verb: "Register a new patient" |
| 2 | Opening lines | Two sentences: "Use this page when ...". "At the end, ...". |
| 3 | `**Who:**` line | The role that does the task. Add one line that sends other roles to their own page |
| 4 | `> **Quick version.**` | The whole task as numbered clauses in one paragraph, no pictures, six items or fewer. On every task page, always near the top |
| 5 | `> **In plain words.**` | A bullet list. Each new term in *italics* with one plain sentence. Leave the box out only if the page has no new term |
| 6 | `## Before you begin` (fixed) | Bullets: sign in (with a link), what to have ready, anything to check first |
| 7 | `## Steps` (fixed) | Numbered steps. More than about 8 steps: split into `### Part 1. ...`, `### Part 2. ...` and keep the numbers running (1 to 15 on the pilot page) |
| 8 | `## What you should see` (fixed) | The result, with a picture, then a `**Check yourself.**` line with a question the reader can answer by looking |
| 9 | `## What happens next` (optional) | Only when the reader must know what the next person or the next screen does |
| 10 | `## If something goes wrong` (fixed) | One block per problem. The message in **bold** exactly as on the screen, then numbered fixes. No dead ends: every block ends with something the reader can do or a named person to ask |
| 11 | `## What to do next` (fixed) | Two to four links to the next pages, then a link to the guide's home page |
| 12 | Closing lines | `*The patients in the pictures are invented. They are not real people.*` then `*Checked against <Product> on YYYY-MM-DD.*` with the date you last checked the page in the running app |

Other page kinds keep the voice and the picture rules, but not the five fixed headings:

| Kind | Pages | Shape |
|---|---|---|
| "Your day" tour | 6, 14, 18, 29, 35, 42 | Title, two opening lines, **Who:**, **In plain words**, one marked picture of the home screen with its key, "What you do here" as a short list with a link per task, "What to do next" |
| Reference | 5, 59, 72, 73, 74, 75 | Title, two opening lines, then tables or short question-and-answer blocks. Link to the task page for the steps |
| Quick card | 28 | One printed page: numbered clauses only, three reused pictures at most |
| Setup | 62 to 70 | "What to give us", "What you will see", "How to check it". No steps on screens the hospital does not use |

## 4. Steps

1. Number every action. Use the Markdown form `1.` and write the real number each time (`3.` after a picture), so the count keeps running after a picture or a table.
2. Say where the reader is before the first action: "Click the **Reception** icon in the menu on the left."
3. Point to the picture inside the step: "(marker 2)" or, the first time a new picture is used, "(marker 1 in Figure 3)".
4. Put extra facts under the step as an indented paragraph, not inside the action sentence.
5. Put the picture after the block of steps it shows, never between a step and its own result.
6. Do not point with "above", "below" or "on the right". Point with the marker number. "In the menu on the left" is allowed for the side menu only.
7. A value the reader types goes in code style: `` `9999908002` ``, `` `34` ``, `` `Kadri` ``.

## 5. How words on the screen are written

| Thing | Write it as | Example |
|---|---|---|
| A button, box, tab, panel or menu item | **Bold**, spelled exactly as on the screen, same capitals | **Save patient**, **More details** |
| A message the screen shows | **Bold** in the "If something goes wrong" block title; in quotes inside a sentence | **The screen says "Please fill: ..." and nothing saves.** |
| A key | **Bold** | **Enter**, **Esc**, **Alt** |
| Something the reader types, an ID, a number | Code style | `SH-26-00465` |
| A term being explained | *Italics*, once | A *token* is ... |
| A screen name | Bold when it is the label the reader clicks or reads on the screen | the **Reception** screen |

Do not write the word "button" unless two things share a name. Copy every label from the running app or from the `.shot.json` file next to the picture, never from memory or from a planning file.

## 6. Pictures

Every picture is a real screen of the running program with the invented <Hospital>. Nobody draws, edits or retouches a picture. The tool is `qa/e2e/docshots/` (read its `README.md`).

### Markers

| Rule | Detail |
|---|---|
| Shape and colour | A filled magenta circle (`#C2185B`) with a white number, and a thin box of the same colour around the thing it names. One colour in the whole guide. The tool draws both |
| How many | 1 to 5 in one picture. If you need more, take two pictures |
| Numbering | Start at 1 in every picture. Number in the order the text mentions the markers. No gaps |
| Placement | The tool puts the circle outside the top-left corner of the thing, so its words stay readable. If the tool prints `WARNING ... no free spot`, split the picture |
| What to mark | The whole control or panel the step uses. Mark a value (the Patient ID number), not its label. Do not put a box on small text that the box would crowd |
| Words in the picture | None. All explanation is in the text and the key |
| The green 1, 2, 3 on the Reception panels | They belong to the program. Say so once in **In plain words** on any page whose pictures show them |

### Framing

- Computer screens: 1366 x 768, light mode, zoom 100%. Owner's phone pages: 390 x 844.
- Crop to what the step needs when a full screen would make the control small. Use the full screen on "Your day" pages.
- The picture must show what the text says: if the step types `Kadri`, the picture shows `Kadri`.
- Never show: the practice password (the password box shows dots only), **Simulate next day** or "Simulated" (crop them out), the second practice brand, or anything from outside the program.
- The orange **Demo data** label and the name "<Hospital>" stay in the pictures. Page 4 explains both.

### The block under every picture

Always these three things, in this order (copy from the pilot page):

```markdown
![Reception screen. Marker 1 is the Reception icon in the left menu. Marker 2 is the search box. Marker 3 is the Patient panel.](../../images/reception/register-patient-01-open-reception.png)

*Figure 1. The Reception screen.*

| Marker | What it is |
|---|---|
| 1 | **Reception** icon in the left menu |
| 2 | Search box: type the mobile number here |
| 3 | **Patient** panel: step 1 of 3, find the patient |
```

- **Alt text:** name the screen, then say what each marker is. 155 characters or fewer where you can; never start with "Image of" or "Screenshot of".
- **Caption:** `*Figure N. One short sentence.*` Figures are numbered 1, 2, 3 in page order, and the text mentions them in that order.
- **Key:** one row per marker. The key has exactly the numbers the picture has. Say what the thing is and, where it helps, what to do with it ("click it to open the form") or whether it is needed or optional.
- A picture without markers (a print shown whole) still has alt text and a caption, and no key.

### Image files

| Rule | Detail |
|---|---|
| Folder | `docs/images/<topic>/`, one folder per topic: `getting-started`, `reception`, `nurse`, `doctor`, `lab`, `pharmacy`, `beds`, `owner`, `records`, `respiratory`, `help` |
| Name | `<page-short-name>-NN-<what>.png`, lower case, hyphens, NN in page order: `register-patient-03-form-basics.png` |
| Link | Relative: `../../images/<topic>/<name>.png` from a page, `../images/<topic>/<name>.png` from the guide's `README.md` |
| Other files the tool writes | `<name>.shot.json` beside the picture (user, time, the words each marker found) and the unmarked original in `docs/images/_raw/<topic>/`. Do not link either one |
| Reuse | Link the picture from its original folder. Never copy a picture into a second folder |
| Spec file | `qa/e2e/docshots/specs/<topic>/<name>.json`, same name as the picture |

## 7. Boxes (admonitions)

Write every box as a Markdown quote that starts with a bold label and a full stop.

| Box | When | Where |
|---|---|---|
| `> **Quick version.**` | Every task page | Under the **Who:** line |
| `> **In plain words.**` | New terms on the page | Under the Quick version |
| `> **Tip.**` | A faster way that is safe to ignore: a keyboard shortcut, a habit that saves a second search | Under the step it helps. Two per page at most |
| `> **Important.**` | A rule that changes the result but harms nobody: "Choose the prefix before your first patient. It cannot change afterwards." | Before the step it affects |
| `> **Warning.**` | Something that cannot be undone, or a patient-safety point: signing a visit, approving a report, **Dispense and bill**, stopping a medicine, a hint that is guidance and not a diagnosis, a draft translation | Before the step it affects, never after |
| `> **Coming soon.**` | Only on pages 35 and 75, and only the one sentence in `../guide-project/20-ceo-decision.md` section 1.3 | - |

Do not stack two boxes on one step. Do not use a box for ordinary information.

The draft-translation warning is always word for word: "The Telugu, Hindi, Tamil and Kannada text on prints is a draft translation. Ask a doctor or staff member at your hospital who reads that language to check it before you give these prints to patients."

## 8. Practice data in the text

- The hospital is <Hospital>. Staff names are the practice staff from the demo notes.
- Use the invented patient the plan gives your pages (`../guide-project/40-plan.md` section 4). Use the same name, mobile and Patient ID in the text and in the pictures. Copy the ID, token number and amounts from the picture you took.
- Mobile numbers are from the invented range that starts 99999. Show them the way the reader types them (`9999908002`) and say once that the screen adds a space.
- No real person, no real phone number, no real email. Use `name@example.com` for an email.

## 9. What never appears

| Never | Say instead |
|---|---|
| A password, a sign-in secret, a web address of the practice site | "your password"; the screen name |
| Names of the software underneath, or developer words | "<Product>", "the screen", "the record", "the address" |
| "AI", "smart", "intelligent", "automatic diagnosis", or that the program decides anything clinical | "The screen suggests. The doctor decides." |
| "simply", "just", "easy", "obviously" | Leave the word out |
| A promise about speed, safety, privacy or the law ("in 2 minutes", "secure", "compliant") | What the screen shows |
| A date or "soon" for something that is not built | The one **Coming soon** sentence on pages 35 and 75; "does not" on page 75 |
| A support name, phone number or email | "your support contact (see the first page of this guide)" |
| "above", "below", "on the right" to point at the screen | The marker number |
| A step, button or screen you did not see in the running program today | Leave it out and tell the PM |
| The back office, or any screen staff do not use | "The <Product> team sets this up for you." |
| Planning words in a page: UNVERIFIED, TODO, TBD, an empty tick box | Confirm it in the program, or leave the claim out |

The word list a script searches for (whole words, any capitals): Frappe, ERPNext, Desk, doctype, API, backend, database, server, JSON, URL, AI, artificial intelligence, smart, intelligent, simply, just, plus the names of the team that built it and of any second demo brand. A page with one of these does not pass.

## 10. Before you hand in a page

1. Do every step yourself in the running program, as the practice user the page names.
2. Open every picture. Count the markers and compare them with the key and with the step text.
3. Read the **Quick version** alone. Is the whole task there?
4. Click every link.
5. Search the page for the words in section 9.
6. Run `node qa/e2e/docshots/check-guide.mjs <your page>` when the screenshots role has delivered it (ticket G-20), and fix every line it prints.
