# Configuration

Two files: `guide.config.json` (read by the tools: `shot.mjs`, `check-guide.mjs`, `publish_wiki.py`) and the run file `tools/<slug>.run.json` (read by the two workflows). Never put a password or token in either: name the env var.

## guide.config.json (project root, or pass `--config`)

| Key | Default | Meaning |
|---|---|---|
| `product` | | Product name as readers see it (used in the closing line check) |
| `root` | `.` | Project root, relative to the config file |
| `baseUrl` | `http://localhost:8000` | The running app (env `GUIDE_BASE_URL` overrides) |
| `home` | `/` | Where a spec without `goto` starts |
| `login` | `{"type":"frappe"}` | `frappe`: API login (`/api/method/login`). `form`: `{"type":"form","path":"/login","user":"#email","password":"#password","submit":"button[type=submit]","success":"/app","check":"/api/me"}` |
| `passwordEnv` | `DEMO_PASSWORD` | Env var holding the demo users' shared password |
| `passwordFile` | | A dotenv file to read that var from when it is not set |
| `userPasswords` | | `{"<user>": "<ENV_VAR>"}` for users with their own password |
| `usernames` | | `{"<short user>": "<login id>"}` when specs use short names |
| `playwrightModule` | `playwright` | Path to an installed Playwright package if it is not resolvable from the cwd |
| `guideDir` | `docs/user-guide` | Markdown guide folder (`README.md` is the home page; files starting `_` are not pages) |
| `imagesDir` | `docs/images` | Images, one sub-folder per topic; `_raw/` holds unmarked originals |
| `specsDir` | | Screenshot specs (scanned for the password) |
| `planFile` | | The plan; page paths written in backticks like `` `02-orders/new-order.md` `` form the expected page list |
| `accent` | `#C2185B` | Marker colour |
| `maxMarkers` | 5 | Markers per picture |
| `viewports` | desktop 1366x768, phone 390x844 | Extra presets |
| `alwaysHide` | toasts | Extra CSS selectors hidden in every shot |
| `bannedWords` | developer words, AI, smart, simply, just | Whole-word errors in pages |
| `planningWords` | UNVERIFIED, TODO, TBD | Errors in pages |
| `fixedHeadings` | Before you begin, Steps, What you should see, If something goes wrong, What to do next | Required on task pages, in order |
| `quickVersion` | true | Require the `> **Quick version.**` box before `## Steps` |
| `nonTaskPatterns` | README, your-day pages | Regexes (paths relative to the guide) for pages without the fixed headings |
| `comingSoonPages` | [] | The only pages allowed to say "Coming soon" |
| `pointWords` | above, below, on the right, on the left | Warnings |
| `closingLine` / `closingProduct` | on / product | `*Checked against <closingProduct> on YYYY-MM-DD.*` required; `false` turns it off |
| `inventedLine` | `are invented` | Text each page with pictures must contain; `false` turns it off |
| `phoneAllowedPrefix` | | Every 10-digit number must start with it (invented range) |
| `wiki` | | `spaceRoute` (required to publish), `startTitle`, `changeRequestTitle`, `imagePrefix`, `privateImages` |

## The run file (`tools/<slug>.run.json`)

| Key | Meaning |
|---|---|
| `slug` | e.g. `acme-guide`; names the runs `<slug>-plan` / `<slug>-build` |
| `product`, `root`, `today` | as usual; `today` because scripts cannot read the clock |
| `docs` | planning folder (default `docs/guide-project`) |
| `guide_dir`, `images_dir` | as in the config |
| `brief` | the owner's request verbatim |
| `context` | what the app is, who reads, what exists, what is unfinished or planned (not to be documented as working), references |
| `environment` | exact commands: URLs, demo users, where the password env var comes from, the browser tool, the reset scripts (only the screenshots role resets) |
| `rules` | hard rules added to every prompt (brand words, no developer words, real pictures only, document only what works, no secrets, do not change the app) |
| `research` | `[{key, title, task, out}]`: normally `inventory`, `doc-patterns`, `personas` (tell the personas task the exact persona keys to use as headings) |
| `personas` | `[{"key": "cashier", "who": "the cashier"}, ...]`: the keys must match the persona card headings |
| `reader_setting` | e.g. "at a small retail chain that has just bought Acme POS" |
| `primary_reader` | e.g. "a cashier with basic English and computer skills" |
| `example_task` | an example task title for the table of contents |
| `pilot_default` | what the CEO should default to for the pilot |
| `ceo_extra_reading` | files the CEO must read (open defects, planned features) |
| `roles` | `pm`, `ceo`, `ver`, `res`, `persona`, `shots` (builder, gate role), `tw1`..`tw4` (builders), `ux`; each `{label, name, model, desc, builder}` |
| `gate_role` | `shots` |
| `fix_rounds`, `signoff` | 1, true |
| `tickets` | added for the build run only (from tickets.json) |
