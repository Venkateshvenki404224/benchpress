# How the best product user guides are written

Research for the first guide made this way (a hospital web app). Date: 2026-11-28. Kept as a finished example of `research/02-doc-patterns.md`; check the URLs again before relying on them.
Method: each source below was fetched or searched on this date. Where a page could not be opened, the gap is marked UNVERIFIED. The last section turns the findings into rules for our guide.

> **Verifier pass, 2026-11-28.** Every URL was requested again (curl, browser user agent) and the key quotes were checked against the fetched page text. Results: 23 of 26 URLs answer 200. Two are dead (404): the Zight blog and the New Relic troubleshooting guide; they are marked below. Shopify answers 403 to a script (bot protection) and was not re-read; its claims stay as the researcher wrote them. Quotes confirmed word for word: Google images (numbered callouts, solid 100% opacity overlay, no blurs or mosaics, no image maps, alt text "155 characters or less", no "Image of", descriptive file names, crop to what matters, be consistent), Google procedures ("Optional:" not "(Optional)", no directional words such as above or below), Google highlights ("Don't pre-announce anything"), Google UI elements (bold, no quotation marks, follow on-screen capitals unless all-caps), Microsoft ("Use one word for a concept, and use it consistently"; "Select the **Modify** button"), Diataxis (both quotes; "we are in this together"), Helix ("This procedure is for patients who are not already in your database", Before you begin with Permissions, Results, What to do next), Notion ("fresh canvas", "best friend", "Was this resource helpful?", "Up next"), digital.gov (four groups including "Test for understanding"). Corrections are marked **[V]**.

## 1. Sources studied

| # | Source | What we used it for | Status |
|---|--------|---------------------|--------|
| 1 | Google developer documentation style guide: [procedures](https://developers.google.com/style/procedures), [UI elements](https://developers.google.com/style/ui-elements), [images](https://developers.google.com/style/images), [notices](https://developers.google.com/style/notices), [highlights](https://developers.google.com/style/highlights) | Step grammar, UI words, screenshots, callouts, notes | Read in full |
| 2 | Microsoft Writing Style Guide: [step-by-step instructions](https://learn.microsoft.com/en-us/style-guide/procedures-instructions/writing-step-by-step-instructions), [describing interactions with UI](https://learn.microsoft.com/en-us/style-guide/procedures-instructions/describing-interactions-with-ui), [writing tips](https://learn.microsoft.com/en-us/style-guide/global-communications/writing-tips) | Verbs, step rules, plain and translatable English | Read in full |
| 3 | Diataxis: [how-to guides](https://diataxis.fr/how-to-guides/), [tutorials](https://diataxis.fr/tutorials/) | Page types and what each must not contain | Read in full |
| 4 | Shopify Help Center: [Adding and updating products](https://help.shopify.com/en/manual/products/add-update-products) | Page anatomy of a big SaaS help article | Read |
| 5 | Notion Help: [Create a page](https://www.notion.com/help/create-your-first-page) | Friendly tone, captions, "Up next" | Read |
| 6 | Zoho Desk Knowledgebase: [Adding a Ticket for a Contact](https://help.zoho.com/portal/en/kb/desk/ticket-management/actions-in-tickets/articles/adding-a-ticket-for-a-contact) | Short task page, two linked procedures | Read |
| 7 | Medical Director Helix (clinical software, UK/AU): [Create an Appointment for a New Patient](https://knowledge.helix.medicaldirector.com/topics/appointment_create_patient_new.html) | The closest match to us: a clinic front-desk task | Read |
| 8 | Freshdesk Support articles, e.g. [Submitting a ticket via the portal](https://support.freshdesk.com/support/solutions/articles/37540-using-the-customer-support-portal) | Agent-portal task pages | UNVERIFIED. Pages redirect to a login, so only search snippets were seen. Do not copy any Freshdesk layout claim from this file. |
| 9 | Plain language: [digital.gov plain language guide](https://digital.gov/guides/plain-language) | Principles for non-expert readers | Landing page only; it names four groups (principles, writing, design, testing for understanding). Detailed rules not read: UNVERIFIED. |
| 10 | Screenshot practice (vendor blogs and style guides): search results listing [Zight](https://zight.com/blog/how-to-annotate-a-screenshot/) (**[V] 404 on 2026-11-28: dead link, do not cite**), [CASL Screenshot Standards](https://kb.uwm.edu/cetl-sandbox/162184), [Medallia style guide](https://docs.medallia.com/medallia-documentation/medallia-product-documentation-style-guide/media/images/screen-captures), [Atlassian community](https://community.atlassian.com/forums/Confluence-articles/Make-every-screenshots-count-in-your-Confluence-documentation/ba-p/3192473) | Numbered callout practice | Search snippets only. The Medallia page itself did not load. Treat as common practice, not as a rule from one authority. |
| 11 | Troubleshooting format: [HelpDocs](https://www.helpdocs.io/templates/troubleshooting-guide/), [Elastic](https://www.elastic.co/docs/contribute-docs/content-types/troubleshooting), [Mozilla](https://support.mozilla.org/en-US/kb/troubleshooting-article-type-best-practices), [Document360](https://docs.document360.com/docs/troubleshooting-articles), [New Relic](https://docs.newrelic.com/docs/style-guide/writing-docs/article-templates/troubleshooting-docs-guide/) (**[V] 404 on 2026-11-28: dead link; the "Cause is optional" point in section 8 has no live source**) | Symptom, cause, fix | Search summary only; pages not opened |

Not found: an official Practo Ray help centre page with steps. Searches returned only marketing and app-store pages ([Practo Ray](https://www.practo.com/ray)). We used Medical Director Helix as the healthcare example instead. Practo is UNVERIFIED as a reference.
Not found: a Zoho or Freshdesk guide that shows numbered screenshot callouts. We saw no annotation pattern from them.

## 2. Page anatomy

Common shape across the sources that we could read.

| Part | What the best pages do | Seen in |
|------|------------------------|---------|
| Title | Names the task exactly, in the reader's words ("Create an appointment for a new patient"). Parallel wording across a section: "Create a profile", "Add an account". A vague title like "Integrating X" is worse than "How to integrate X". | [Diataxis](https://diataxis.fr/how-to-guides/), [Microsoft](https://learn.microsoft.com/en-us/style-guide/procedures-instructions/writing-step-by-step-instructions), Helix |
| One-line intro | Says who the page is for or what they get. Must add something the title does not. Notion: "Every page you create in Notion is a fresh canvas...". Helix: "This procedure is for patients who are not already in your database." | Microsoft, Notion, Helix |
| Before you begin | Permissions and things to have ready. Helix lists the required user permissions here. Shopify has no section and puts requirements into notes inside the steps (weaker, readers miss them). | Helix, Shopify |
| Steps | Numbered list, one action each, under a "Procedure" or "Steps" label. | All |
| Result | What the reader sees when done. Helix has a "Results" part and "What to do next". | Helix, [Google](https://developers.google.com/style/procedures) |
| What to do next | Links to the next likely task (edit, cancel, mark no-show). Notion ends with an "Up next" card. | Helix, Notion |
| Related links | Inline links in the text, or a short list at the end. | Shopify, Helix |
| Feedback | "Was this resource helpful?" thumbs. Useful online; not needed in a printed or Markdown guide. | Notion |
| On-page contents | A short "In this help doc" list for pages with several tasks. | Notion |
| Long pages | One H2 per task. Each H2 starts with one sentence, then the steps. Shopify splits Desktop and Mobile steps into separate panels. | Shopify |

Page types. Diataxis separates four kinds of writing and says not to mix them:
- **Tutorial**: a guided first walk-through that leads to a result. "State the expected result at each step." Use "we". [Source](https://diataxis.fr/tutorials/)
- **How-to guide**: "directions that guide the reader through a problem or towards a result". No teaching or digression inside. [Source](https://diataxis.fr/how-to-guides/)
- **Reference** and **explanation**: kept on their own pages and linked. Diataxis says to link to a reference for full option lists, not put every option into the how-to.

## 3. How steps are written

Rules that agree across Google and Microsoft.

1. **Numbered list for a multi-step task.** A single step can be a bullet. ([Microsoft](https://learn.microsoft.com/en-us/style-guide/procedures-instructions/writing-step-by-step-instructions))
2. **One action per step.** Split steps that feel long. Short steps in the same place on screen may be combined. ([Google](https://developers.google.com/style/procedures), Microsoft)
3. **Start with a verb** ("imperative"): "Click **More**, and then click **Download**." Full sentence, capital letter, full stop.
4. **Place before action.** "On the **Design** tab, select **Header Row**." Not the reverse.
5. **Goal before action** when a step has a goal: "To start a new document, click **File > New > Document**." ([Google](https://developers.google.com/style/procedures))
6. **Action first, then the result in the same paragraph.** "Click **Run**. The query results appear after the query runs."
7. **Optional steps** start with "Optional:" (Google) and never "(Optional)".
8. **Conditions come before instructions** ("If the patient has no phone number, leave the box empty."). ([Google highlights](https://developers.google.com/style/highlights))
9. **No directions like "above" or "to the right".** Google and Microsoft both avoid them because screens change and screen readers do not see them. For us, the numbered marker on the screenshot replaces them.
10. **Include the finishing action** such as **Save** or **OK**. ([Microsoft](https://learn.microsoft.com/en-us/style-guide/procedures-instructions/writing-step-by-step-instructions))
11. **Keep a procedure short enough to fit one screen** when possible. Split long tasks into sub-tasks with their own headings.
12. **Menu paths** may use ">" (Microsoft, Google). Microsoft warns that screen readers may read "Menu > Go To > Folders" as "Menu Go To Folders". For non-technical readers we prefer separate steps.

Real step examples:
- Shopify: "From the Products page, click Add product." / "In the Page title field, enter a descriptive title for your product."
- Zoho: "Click the **Customers** module." / "On the _Add Ticket_ page, enter a description and update the values for the other fields."
- Helix: "In the Select Patient field, enter the patient's name, and then select Add patient name from the list." / "To confirm and create an appointment for a patient, click Create appointment."

## 4. How UI words are written

| Rule | Example | Source |
|------|---------|--------|
| Bold the label exactly as it appears on screen | In the **Name** field, enter an account name. | [Google UI elements](https://developers.google.com/style/ui-elements) |
| Do not write the word "button" or quote marks | Click **OK**. Not: Click the "OK" button. (Microsoft still allows "Select the **Modify** button" when it avoids confusion.) | Google, [Microsoft](https://learn.microsoft.com/en-us/style-guide/procedures-instructions/describing-interactions-with-ui) |
| Match capitalisation to the screen; if labels shout in capitals, use sentence case | Click **Refresh**, not **REFRESH** | Google |
| Do not use a label as a verb | To save the settings, click **Save**. Not: **Save** the settings. | Google |
| Verbs: click or select (screens), tap (phones), enter or type (text), choose (an option by preference), go to (a tab or page), open (app, pane, file), turn on / turn off (switches), select and clear (checkboxes) | Clear the **Header row** checkbox. | Google, Microsoft |
| Microsoft prefers input-neutral verbs ("select") over "click" or "swipe" | Select **Open in new tab**. | Microsoft |
| Use "in" for dialogs, fields, lists; "on" for pages, tabs, toolbars | On the **Edit** tab, click **Save**. | Google |
| Icon-only buttons: name the icon as its tooltip says, and show the icon | Select **More actions** (three dots). | Google, Helix (icons shown in steps) |
| Keys: say which key to press | ...type `custom function`, and then press **Enter**. | Google |
| Italic for page names (Zoho only) | On the _Search Results_ page | Zoho |

Decision for us: pick one verb pair (see section 9) and use it every time. Microsoft says "Use one word for a concept, and use it consistently" ([writing tips](https://learn.microsoft.com/en-us/style-guide/global-communications/writing-tips)).

## 5. How screenshots are annotated

What the authorities say:
- Use an image only when it explains something hard to say in words. Crop to the part that matters. Keep the same look across the whole set. ([Google images](https://developers.google.com/style/images))
- **Use numbered callouts for description references, not detailed annotations inside the image.** Do not embed captions in the image. Put any new information in the text, not only in the picture. Do not use image maps; give a text list after the image instead. ([Google images](https://developers.google.com/style/images))
- Introduce an image with a full sentence. **[V] Exact rule:** the sentence "can end with a colon or a period; usually a colon if it immediately precedes the image". A screenshot that directly follows a procedure step needs no introduction. (Google)
- Do not say "the image above". **[V] Source corrected:** the ban on "above" and "below" comes from Google's [procedures](https://developers.google.com/style/procedures) page (no directional language). The [images](https://developers.google.com/style/images) page shows numbered figure captions ("**Figure 1.** ...") and refers to them as "In figure 1, ...". So: give each figure a number and refer to it by that number. (Google)
- Hide personal data with a solid, fully opaque box. "Don't use blurs or mosaics, because they can be reversed." Flatten layered files. (Google)
- Alt text: under 155 characters, no "Image of", describe what matters in context. (Google)
- Descriptive file names. (Google)
- Screenshot images should be high resolution (Google asks for a 2x version, which we cannot do from 1x captures). Do not upscale.

Common practice from vendor guides (search snippets, see section 1 row 10; treat as UNVERIFIED as a standard):
- Numbered labels for sequential instructions; explanatory text kept outside the interface, not on top of it.
- Keep callouts few. If a screenshot needs more than three or four, split it into more than one image.
- Put numbered markers consistently, in a rectangle, at the same side of the element throughout.
- Use one callout colour. Use a box or arrow to point at an element.
- Prefer fake demo data over blurring. Crop out sensitive areas.
- Use the same browser zoom (100%) and window size for every capture; avoid dark mode.

Where we saw it in the products: Shopify's article has no annotated screenshots, only small inline icons with alt text, so the text carries the steps. Notion uses two plain captioned screenshots ("New page", "Edit bar"). Helix places plain screenshots after key steps and shows icons inside the steps. We saw no numbered-callout screenshots in the product pages we could read. Numbered callouts are therefore our own choice, taken from Google's rule above, not a pattern we saw in Shopify, Notion, Zoho or Helix.

## 6. Tone for non-technical readers

- Second person ("you"), active voice, friendly but not silly. "Don't pre-announce anything." ([Google highlights](https://developers.google.com/style/highlights))
- Short, simple sentences; standard word order (subject, verb, object). Turn long sentences into lists or tables. Avoid idioms and culture-specific phrases. ([Microsoft writing tips](https://learn.microsoft.com/en-us/style-guide/global-communications/writing-tips)). This matters for us: many readers use English as a second language, and Indian clinics may machine-translate the guide.
- Include small words ("the", "that"); they make sentences easier to read and to translate. (Microsoft)
- Limit sentence fragments, and avoid stacks of describing words. (Microsoft)
- Use only common abbreviations, and explain others at first use. (Microsoft)
- "We" is right for tutorials ("We are in this together") and wrong for how-to steps. ([Diataxis](https://diataxis.fr/tutorials/))
- Notion shows a warmer voice is acceptable in an intro ("The `/` command will quickly become your best friend") but steps stay plain.
- Write from the user's goal, not from the machine: "How-to guides must be written from the perspective of the user, not of the machinery." (Diataxis)
- Test for understanding with real readers. digital.gov lists "Test for understanding" as one of four plain-language groups ([source](https://digital.gov/guides/plain-language)). Details UNVERIFIED.

## 7. Notes, tips and warnings

From [Google notices](https://developers.google.com/style/notices):
- Three kinds: **Note** (useful, not critical), **Caution** (proceed carefully), **Warning** (don't do this, or it cannot be undone).
- Use a note only when the information is not needed for the current task and does not break the flow.
- Not for prerequisites (put those before the step), not for a full step, not for anything the reader needs to succeed, not for "expected results".
- Do not stack two notices in a row or nest them. Use few of them.

For a hospital guide this means: a patient-safety or data-loss point (for example, a dose, or deleting a record) is a Warning and goes right before the step. Everything the reader must do stays in the numbered steps.

## 8. Troubleshooting and FAQ blocks

From the troubleshooting sources (search summaries; pages not opened, so UNVERIFIED in detail): [HelpDocs](https://www.helpdocs.io/templates/troubleshooting-guide/), [Elastic](https://www.elastic.co/docs/contribute-docs/content-types/troubleshooting), [Mozilla](https://support.mozilla.org/en-US/kb/troubleshooting-article-type-best-practices), [Document360](https://docs.document360.com/docs/troubleshooting-articles).
- Name the **symptom** in the reader's words, or the exact on-screen message. People search for what they see, not for the cause.
- Layout: **Symptom, Cause (only if known), Fix.** Omit the cause rather than guess.
- Fix is numbered steps, directly under the symptom.
- One problem per entry. If one symptom has several causes, give each its own sub-heading.
- Sources differ on whether "Cause" is required (New Relic treats it as optional). **[V]** The New Relic page now returns 404; treat this point as UNVERIFIED. Our own rule (omit the cause when unknown) does not depend on it.

FAQ: Notion's page we read had none, and Shopify and Zoho showed none in the pages read. We found no verified FAQ pattern in those products. Our guide adds a short "Common questions" block per role, written as the question a staff member would say aloud, with a two-to-four-line answer and a link to the full task page.

## 9. What this means for the guide (the hospital app)

### 9.1 Page template (every task page)

```
# <Task in the user's words>            e.g. "Register a new patient"
One sentence: who this is for and what they will have at the end.
Time: about N minutes    Who: Receptionist
## Before you begin        (permissions, things to have ready; bullets)
## Steps                   (numbered; one action; screenshot after the step block)
   Figure N.  <caption>
   Marker legend: 1 = ..., 2 = ...   (text list that matches the numbers)
## What you should see     (the result, one or two sentences)
## If something goes wrong (Symptom -> Fix, only for known problems)
## What to do next         (links)
```

Reasons: Helix anatomy (before, procedure, results, next), Google rules for notes and images, Diataxis (one page, one task, no digression).

### 9.2 Step rules for our writers

1. One action per step, imperative verb, full sentence, ends with a full stop.
2. Say where you are before the action: "On the **Reception** screen, ..." **[V]** Use the screen names the app really shows, never a name from the requirements.
3. Bold the exact label as shown on screen. Never write the word "button" unless two things share a name.
4. Fixed verbs: **click** (desktop, our staff use mouse and keyboard), **tap** (owner phone pages only), **type** (text in a box), **choose** (pick from a list), **go to** (a screen), **turn on / turn off** (switches), **select / clear** (checkboxes). Do not mix. Note: Microsoft prefers "select" over "click"; Google accepts "click". Our readers are non-technical and many use phones, so we choose the plainest pair. Decision for the PM to confirm.
5. Result after the action, in the same step: "Click **Save**. A green message says **Saved**." **[V]** Example only: not every screen shows a green message. Describe the result the screen really shows.
6. Conditions first: "If the patient is new, click **New patient**." **[V]** Example only: writers must copy labels from the running app, never from this file's examples.
7. Optional steps begin "Optional:".
8. Do not use "above", "below", "on the right". Point with the numbered marker.
9. No code words: no "doctype", "API", "Desk", "ERPNext" and so on (project hard rule 1). Explain any unavoidable term the first time in a short "In plain words" line.
10. Keep to about 8 steps per procedure. Split longer tasks into numbered sub-tasks, each with its own screenshot.

### 9.3 Screenshot rules for our screenshot role

1. One screenshot per step group; do not show the whole screen if a crop explains it. Desktop 1366x768, owner phone 390x844, browser zoom 100%, light mode, same window size every time. **[V]** If every signed-in screen on the demo site shows a "Demo data" badge or a second demo brand, decide once (PM) whether to crop the header or keep the badge, and never mix two brands in one chapter.
2. Numbered markers: a filled circle with a white number, one colour for the whole guide, placed just outside the top-left corner of the element so the control stays visible. Number in the order of the steps. Maximum 4 to 5 per image; split into two images if more.
3. A thin rectangle in the same colour around the element the marker names. Use arrows only when a box would hide something.
4. Never put explanation text inside the image. The text list under the image says what each number means ("1 = the search box; type the patient's name here"). This follows Google's rule on callouts.
5. Every screenshot comes from the running app with the invented demo hospital's data. No real person, number or password. Hide anything that slipped in with a solid opaque box, not a blur.
6. File names are descriptive: `images/reception/register-patient-01-form.png`. Folder per topic.
7. Alt text under 155 characters, no "Image of". Example: "Registration form with numbered markers 1 to 4."
8. Keep a Figure number and a caption: "Figure 3. The check-in screen."
9. A text version of every marker legend is mandatory so the page works without the image.

### 9.4 Tone for our readers

- "You", active voice, short sentences, one idea per sentence, present tense.
- Friendly intro, plain steps. No jokes in steps. No "simply" or "just" (they hide difficulty from a nervous reader). This last point is our own advice, not from a source above.
- Write for translation: no idioms, include "the" and "that", one word per idea. Our rule of terms: use one name per screen and one name per role everywhere.
- Mark patient-safety points as **Warning**, placed before the step they affect.
- Use "Coming soon" only for planned features the CEO approves (hard rule 4).

### 9.5 Suggested page set per role

Tutorial first (a guided first hour per role, "we" voice, expected result at each step), then how-to pages (one task each), then a short reference (screen tour, glossary, role permissions), then a troubleshooting and common questions page per role. This follows the four Diataxis types and keeps them separate.

## 10. Open items and UNVERIFIED list

- Practo Ray help centre structure: not found (UNVERIFIED).
- Freshdesk and Zoho screenshot callout style: not seen (UNVERIFIED). Freshdesk articles need a login.
- Plain-language rules at digital.gov: only the landing page was read (UNVERIFIED).
- Vendor-blog screenshot advice (callout count, colour, side): search snippets only (UNVERIFIED as a standard).
- Troubleshooting format sources: summaries only (UNVERIFIED in detail).
- The tutorial "we" voice and the click vs select choice need the PM and persona reviewers to confirm with the first sample page.
