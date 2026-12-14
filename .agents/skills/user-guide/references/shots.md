# Screenshots with shot.mjs

```
cd <folder with shot.mjs and specs/>           # Playwright must be resolvable, or set playwrightModule
export DEMO_PASSWORD=...                         # or let passwordFile load it; never printed
node shot.mjs specs/orders/new-order-01-open.json        # files or folders (folders run in name order)
node shot.mjs --again specs/orders/                       # re-run data-changing specs after a reset
```

Each shot writes `<imagesDir>/<topic>/<name>.png` (marked; the only file pages link), `<imagesDir>/_raw/<topic>/<name>.png` (unmarked) and `<name>.shot.json` (user, viewport, time, and the visible words each marker found: copy labels from here).

## Spec

```json
{
  "id": "OR-04",
  "user": "cashier",
  "viewport": "desktop",
  "goto": "/app/orders",
  "output": "docs/images/orders/new-order-01-open.png",
  "changesData": false,
  "steps": [
    { "expect_text": "Demo Store" },
    { "fill": "role=combobox|Phone, name or order ID", "value": "9999908002" },
    { "wait_text": "No match found" }
  ],
  "markers": [
    { "n": 1, "label": "Search box", "target": "role=combobox|Phone, name or order ID" },
    { "n": 2, "label": "New order button", "target": "role=button|New order", "shape": "circle+box" }
  ],
  "crop": { "target": "css=main", "padding": 24 }
}
```

- `user`: a demo user, or `none` (signed out). Sessions are saved per user and renewed when stale (after a reset).
- `viewport`: `desktop` (1366x768), `phone` (390x844), a config preset, or `{width,height}`.
- `steps`: `goto`, `click`, `fill` (+`value`), `type` (key by key), `select`, `press` (+optional `target`), `hover`, `scroll`, `wait` (target or ms), `wait_text`, `expect_text` (stops the run if the demo state is wrong: always check the demo company name first), `offline` (true/false), `viewport`.
- Targets: `role=button|Exact name`, `text=Visible text`, `label=Field label`, `placeholder=Hint`, `css=#id` or a bare selector; object form `{"role":"button","name":"Save","nth":1}`.
- `markers`: `n` (matches the text and the key), `label` (alt text words), `target`, `shape` (`circle+box` default, `circle`, `box`), optional `pad`. 1 to 5.
- `crop`: `{"target": ..., "padding": 24}` (grown so every circle stays inside; minimum 640x300) or a page-pixel box `{"x","y","width","height"}`. `fullPage: true` for a whole scrolling page. `settleMs` (default 600). `hide`: extra selectors. `keepAlerts: true` to show `role=alert` boxes. `allowNoMarkers: true` for a plain picture (prints).

## What the tool guarantees

A missing or invisible target stops the run (`FAIL: ...`): never a half-marked picture. Each circle is placed on the candidate spot (about 40 around the element) that covers the least visible text, no other marker's box and not its own element; `WARNING ... no free spot` means aim at a bigger element or split the shot. Toasts and the caret are hidden. The overlay is removed right after the capture; nothing is saved in the app. A `changesData` spec is recorded in `.docshots-ran.json` before its first step and refuses a second run until `--again` (a second run would create a second record and the page's pictures would stop agreeing).

## Recipes

- **A print:** open the app's print view URL from the screen the page describes; set the viewport width to the paper width in pixels (80 mm = 302, A5 = 559, A4 = 794) with `fullPage`; crop the print toolbar off; `allowNoMarkers` or mark text on the paper.
- **A phone picture:** `"viewport": "phone"`, wait for cards to load, mark something small.
- **A chain that changes data:** number the spec files `01-`, `02-`, run the chain once in one command, in plan order; repeat only read-only specs; only the screenshots role resets and then deletes `.docshots-ran.json`.
- Always open the picture with your own eyes before you link it.
