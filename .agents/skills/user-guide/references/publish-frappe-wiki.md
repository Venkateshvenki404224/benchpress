# Publish the guide to a Frappe Wiki (v3)

Tested on Frappe 16.55 + Wiki 3.5 (29 Nov 2026: one space, 14 sections, 73 pages, 131 images).

## Access

- Ask the owner for an API key and secret (User → API Access) or an Administrator login. Keep them in a `chmod 600` file in your scratchpad and export `WIKI_URL` and `WIKI_TOKEN="<key>:<secret>"`. Never print them, never commit them, never save them to memory. If the owner pasted them in chat, tell them to rotate afterwards.
- Token auth (`Authorization: token key:secret`) works for every call below with no CSRF token. (Cookie sessions need the CSRF token from `/desk` for PUT/DELETE.)
- Check: `curl -s -H "Authorization: token $WIKI_TOKEN" $WIKI_URL/api/method/frappe.auth.get_logged_user`.

## Space

```
POST /api/resource/Wiki Space
{"space_name":"Acme POS","route":"acme-pos","is_published":1,"allow_contributions":0,
 "show_in_switcher":1,"space_icon":"lucide-book-open","roles":[{"role":"All","permission_level":"Read"}]}
```

- `is_published: 1` + roles `[All: Read]` = visible to every **signed-in** user; signed-out visitors get 404. `is_published: 0` hides it from everyone, admin included. A role like `System Manager: Read` makes an admin-only space.
- The response gives `name` (the space docname, used below) and `root_group`.

## Pages

`publish_wiki.py` (in `tools/`) does it from `guide.config.json` (`wiki.spaceRoute` must equal the space route):

```
python3 publish_wiki.py plan                 # dry run: sections, pages, routes; must show problems: 0
python3 publish_wiki.py push <space docname> # uploads images (cached), one change request with every section and page
```

- Sections come from the guide README's `### Part N. Title` headings; pages are the links in the table rows under each heading, in order; the README becomes the first page in a "Start here" section; each page's `# Title` becomes its wiki title (and is removed from the body).
- Links between pages are rewritten to wiki routes. **Route rule:** `<space route>/<slug(section)>/<slug(title)>`, where slug = lower case, apostrophes dropped (`patient's` → `patients`), every other run of non-alphanumerics → `-`.
- Images are uploaded once (`/api/method/upload_file`, cached by path and modification time) as public files by default (`privateImages: true` for private; private files may not show to non-admin readers).

## Change request flow

```
CR=wiki.frappe_wiki.doctype.wiki_change_request.wiki_change_request
GET  /api/method/$CR.diff_change_request?name=<cr>&scope=summary     # review
GET  /api/method/$CR.check_outdated?name=<cr>                         # must be 0
POST /api/method/$CR.submit_change_request   -F name=<cr>
POST /api/method/$CR.approve_change_request  -F name=<cr>
POST /api/method/$CR.merge_change_request    -F name=<cr>             # publishes; returns a revision name
```

Operations (`apply_cr_operations`, JSON body `{name, base_version, operations}`): `create_node` (temp_key, parent_key, title, is_group, is_published, content, order_index), `update_content` / `update_node`, `delete_node`, `move_node`, `reorder_children`. **`doc_key` in an operation is the change request's own key from `get_cr_tree` (12 hex), not the Wiki Document name**; map `document_name → doc_key` from the tree. Content is raw Markdown (HTML renders as literal text). `apply_cr_operations` can return `ok: None` without applying anything when an op type or key is wrong: always check `diff_change_request` afterwards.

## Updating later

`python3 publish_wiki.py fix <space> go` reads the wiki's real routes, uploads new or changed pictures, rebuilds every body and puts only the changed pages in a new change request (via `update_content` with the tree's doc_keys). Then submit/approve/merge. Pages added to the guide need a `push`-style create (or create them in the wiki first).

## Verify (always)

As a signed-in user: every page returns 200, every internal link resolves, every image returns 200 `image/png`; signed out returns 404 for a signed-in-only space. Open one page in a real browser and look at the picture and its key.
