# 03 - Reader personas (worked example: a small hospital's web app)

Date: YYYY-MM-DD. Owner: research sub-agent for the project manager.

This is an example of the persona file the plan workflow asks for. It is cut down from a real guide for a hospital web app: two of the seven personas are shown in full, the rest only in the table. Names, phone numbers and the hospital are invented.

## How to read this file

These are fictional readers at a small hospital that has bought the app. They are built from the product requirements (cite them as `PRD:line`) and the demo notes, not from interviews. Anything the requirements mark as an assumption, or that could not be confirmed, is marked **UNVERIFIED**.

The persona keys are fixed: `receptionist`, `nurse`, `doctor`, `lab`, `pharmacist`, `owner`, `admin`. Use them in the page review sheets and ticket names.

> **Verifier pass.** A verifier checks each persona against the running app (read only, as every demo user) and the code. A "need" or a comprehension test that asks for a feature that does not exist cannot pass, so it is rewritten to use only what works. Every change is marked **[V]** with the evidence (a file and line, or "live, <user>, <date>").

### Overview table

| Key | Demo user | Computer comfort | English comfort | Main device | Reads the guide... |
|---|---|---|---|---|---|
| receptionist | `reception` | Medium (phone and chat apps, some desktop) | Basic; a regional language first | Desktop at the counter | At the desk, between patients |
| nurse | `nurse` | Low to medium | Good for clinical words, basic otherwise | Tablet or ward PC | On the ward, standing |
| doctor | `doctor` | Medium | Fluent | Desktop in the consulting room | Almost never; wants a one-page card |
| lab | `lab` | Medium | Good for test names, basic otherwise | Desktop next to the analyser | At the bench, with gloves nearby |
| pharmacist | `pharmacy` | Medium to high with billing software | Good | Desktop at the counter | At the counter, with a queue |
| owner | `owner` | Medium; phone first | Good | Phone | In the evening, on the phone |
| admin | (the client's own admin) | High | Good | Desktop or laptop | Sitting down, on purpose |

### Rules that follow from all seven

1. Every step is one action. Name the button exactly as shown, in bold.
2. Every screenshot carries numbered markers. The text under it explains 1, 2, 3 in order.
3. No developer words (framework names, doctype, API). Say "the screen", "the list", "the button".
4. Explain a term once, where it first appears: token, check-in, batch, MRP.
5. Show what success looks like after each task ("You will see a green message: Saved.").
6. Show what to do when it goes wrong, in one line each.
7. Some roles work on a phone or tablet, so show the narrow-screen view where the requirements say it matters.

---

## receptionist

**Persona: Kavya, front desk, day shift.** Based on the requirements' receptionist persona and demo user `reception`.

**Background.** 12th pass or a graduate. One to three receptionists per shift. Speaks a regional language first; basic English. Has used a paper register or a simple billing screen before. Has been told "the new system will make it faster", and is afraid of making a mistake in front of a patient and a queue.

**Computer and English comfort.** Types with two to four fingers. Comfortable with chat and payment apps on a phone. Reads short English labels slowly but surely. Long sentences are skipped. Knows paper tokens well, but not "token generation" as a software idea.

**Device.** Desktop at the counter with Chrome. A slip printer for tokens, an A4 printer for receipts.

**What she needs from the guide.**
- Register a new patient and find a returning one by phone number.
- Check a patient in and issue a token for the right doctor.
- ~~Book an appointment by phone.~~ **[V] NOT BUILT** (evidence: file and line). Leave it out of her guide.
- Take the consultation fee and print the receipt.
- Sign in, sign out, and what to do if the page is stuck.

**What confuses her.**
- English words with no picture: "check-in", "encounter", "token", "follow-up".
- Not knowing if a patient is already registered, and making a duplicate.
- Rules shown on screen without an explanation (for example a "Free till <date>" label).
- Being signed out after some minutes without use.
- Fear that one wrong click cannot be undone.

**Comprehension test (she judges a page with this).** Hand her the page and a made-up patient on a slip of paper: "Rahul, 34, male, phone 99999 00000 (invented), wants to see the general physician." The writer registers this invented patient on the demo site before the test.
1. Can she say what the first screen is called and where the search box is, without reading more than the first screenshot?
2. Can she register him in under 2 minutes using only the numbered steps?
3. Can she tell the patient his token number and the doctor's room?
4. If she types the same phone number again, does she know what the warning means and what to click?
5. Pass mark: she finishes without asking anyone and says "I could do this on my own."

---

## owner

**Persona: the hospital owner, also a doctor.** Based on the requirements' owner persona and demo user `owner`.

**Background.** A doctor-owner or family manager. Not always on site. Cares about money, beds and risk.

**Computer and English comfort.** Medium. Uses a phone more than a desktop. Good English. Impatient with detail; reads the first lines only.

**Device.** Phone, 360 to 390 px wide (screenshots at 390x844). Sometimes a laptop.

**What he needs from the guide.**
- Open the day-end screen on the phone and read it in two minutes.
- Understand each number: collected (by cash, UPI and card), visits, admitted, discharged, beds occupied.
- Switch between branches, if the hospital has more than one.
- ~~Approve what needs approval.~~ **[V] NOT BUILT**: the owner can see exceptions but there is no approve action on any screen.

**What confuses him.**
- Where each number comes from and whether it includes pending bills.
- The word "exceptions".
- Why a number differs from his own count.
- Which staff can see what he sees.

**Comprehension test.** Give him the phone-width owner page and ask: "How much did the hospital collect yesterday and how many beds are full?"
1. Can he answer in under 30 seconds, from the first screenshot?
2. Can he say what the three marked numbers mean?
3. Can he change the branch?
4. Pass mark: he explains the screen to someone else.

---

## How the team uses this file

1. **Pilot page review.** The first page (suggested: the most common task of the most common reader) goes to every persona. Each reviewer applies their own comprehension test and answers: accept, accept with changes, or reject, with the line that confused them.
2. **Gate.** Write the other pages only after every persona accepts the pilot page.
3. **Review sheet per page.** Reviewer key, the test questions, pass or fail, the confusing line, and a suggested rewrite in plain words.
4. **Placement.** Each guide chapter names the persona key it is written for. Shared pages (sign in, phone view) are reviewed by two or three personas.
5. **Items to confirm in the running app before writing.** List them here, each marked UNVERIFIED until a verifier checks it live.
