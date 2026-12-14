#!/usr/bin/env python3
"""Publish a Markdown user guide (README.md + part folders + images) into a Frappe Wiki v3 space.
Part of the user-guide skill.

usage: publish_wiki.py [--config guide.config.json] plan            dry run: sections, pages, routes, link/image problems
       publish_wiki.py [--config guide.config.json] push <space>    upload images (cached) + one change request with all pages
       publish_wiki.py [--config guide.config.json] fix <space> [go] re-read the wiki's real routes; update pages whose body changed
After push/fix: submit, approve and merge the change request (see references/publish-frappe-wiki.md).

Credentials come from the environment only: WIKI_URL and WIKI_TOKEN ("api_key:api_secret"). Never printed.
Structure: the guide README's "### Part N. Title" headings are the sections; the page links in the table rows under each
heading are the pages, in order. The README itself becomes the first page, in a "Start here" section.
"""
import json, os, re, subprocess, sys, urllib.parse
from pathlib import Path

argv = sys.argv[1:]
cfg_path = None
if '--config' in argv:
    i = argv.index('--config'); cfg_path = argv[i + 1]; del argv[i:i + 2]
if not cfg_path:
    d = os.getcwd()
    while True:
        if os.path.exists(os.path.join(d, 'guide.config.json')):
            cfg_path = os.path.join(d, 'guide.config.json'); break
        if os.path.dirname(d) == d:
            sys.exit('guide.config.json not found (pass --config)')
        d = os.path.dirname(d)
C = json.loads(Path(cfg_path).read_text(encoding="utf-8"))
ROOT = os.path.abspath(os.path.join(os.path.dirname(cfg_path), C.get('root', '.')))
G = str((Path(ROOT) / C.get('guideDir', 'docs/user-guide')).resolve())
if not Path(G).is_relative_to(Path(ROOT).resolve()):
    sys.exit('guideDir must be in the configured project root')


def guide_path(value):
    path = (Path(G) / value).resolve()
    if not path.is_relative_to(Path(G)):
        sys.exit('Guide references a file outside the guide directory')
    return path
WC = C.get('wiki', {})
SPACE_ROUTE = WC.get('spaceRoute') or sys.exit('guide.config.json: wiki.spaceRoute is required')
START_TITLE = WC.get('startTitle', 'Welcome to the %s user guide' % C.get('product', 'product'))
CR_TITLE = WC.get('changeRequestTitle', '%s user guide' % C.get('product', 'Product'))
IMG_PREFIX = WC.get('imagePrefix', SPACE_ROUTE)
PRIVATE = '1' if WC.get('privateImages') else '0'
CACHE = os.path.join(os.path.dirname(os.path.abspath(cfg_path)), '.wiki-uploads.json')
CR = 'wiki.frappe_wiki.doctype.wiki_change_request.wiki_change_request'
URL, TOKEN = os.environ.get('WIKI_URL', '').rstrip('/'), os.environ.get('WIKI_TOKEN', '')
if not URL or not TOKEN:
    sys.exit('set WIKI_URL and WIKI_TOKEN (api_key:api_secret) in the environment')


def slug(s):
    s = s.lower().replace("'", '').replace('\u2019', '')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def call(path, *args, data=None):
    cmd = ['curl', '-fsS', '--max-time', '45', '-H', 'Authorization: token ' + TOKEN, '-H', 'Accept: application/json', URL + path, *args]
    out = subprocess.run(cmd, input=data, capture_output=True, text=True).stdout
    try:
        return json.loads(out)
    except Exception:
        sys.exit('bad response from %s: %s' % (path, out[:400]))

# ---- structure from the guide home page ----
readme = guide_path('README.md').read_text(encoding='utf-8')
START = {'file': 'README.md', 'section': 'Start here', 'title': START_TITLE}
sections, pages = ['Start here'], [START]
cur = None
for line in readme.splitlines():
    m = re.match(r'^### Part (\d+)\. (.+)$', line)
    if m:
        cur = '%s. %s' % (m.group(1), m.group(2).strip())
        sections.append(cur)
        continue
    if cur and line.startswith('| ['):
        m = re.match(r'^\| \[[^\]]+\]\(([^)#]+\.md)\)', line)
        if m and not any(p['file'] == m.group(1) for p in pages):
            pages.append({'file': m.group(1), 'section': cur})

problems = []
for p in pages:
    path = guide_path(p['file'])
    if not path.is_file():
        problems.append('missing file ' + p['file'])
        continue
    md = path.read_text(encoding='utf-8')
    if 'title' not in p:
        h1 = re.search(r'^# (.+)$', md, re.M)
        p['title'] = h1.group(1).strip() if h1 else os.path.basename(p['file'])[:-3]
    p['route'] = '%s/%s/%s' % (SPACE_ROUTE, slug(p['section']), slug(p['title']))
by_file = {p['file']: p for p in pages}
all_md = {os.path.relpath(os.path.join(r, f), G) for r, _, fs in os.walk(G) for f in fs if f.endswith('.md') and not f.startswith('_')}
not_in = sorted(all_md - set(by_file))

LINK = re.compile(r'(?<!!)\[([^\]]*)\]\(([^)\s]+)\)')
IMG = re.compile(r'!\[([^\]]*)\]\(([^)\s]+\.(?:png|jpg|jpeg|gif|webp))\)', re.I)


def body_for(p, urls, collect=None):
    md = guide_path(p['file']).read_text(encoding='utf-8')
    md = re.sub(r'\A# .+\n+', '', md, count=1)          # the wiki shows the title itself
    base = os.path.dirname(os.path.join(G, p['file']))

    def img(m):
        f = str(guide_path(Path(base) / m.group(2)))
        if collect is not None:
            collect.add(f)
            return m.group(0)
        if f in urls:
            return '![%s](%s)' % (m.group(1), urls[f])
        problems.append('%s: image not uploaded %s' % (p['file'], m.group(2)))
        return '*(%s)*' % m.group(1)

    def link(m):
        text, target = m.group(1), m.group(2)
        if re.match(r'^(https?:|mailto:|#)', target):
            return m.group(0)
        path, _, anchor = target.partition('#')
        f = os.path.relpath(os.path.normpath(os.path.join(base, path)), G)
        if f in by_file:
            return '[%s](/%s%s)' % (text, by_file[f]['route'], '#' + anchor if anchor else '')
        problems.append('%s: link not in guide %s' % (p['file'], target))
        return text

    md = IMG.sub(img, md)
    if collect is None:
        md = LINK.sub(link, md)
    return md


imgs = set()
for p in pages:
    if 'route' in p:
        body_for(p, {}, imgs)
missing_imgs = sorted(f for f in imgs if not os.path.exists(f))



def upload_images():
    """Upload every referenced image not yet in the cache (cache key: absolute path + file mtime)."""
    urls = json.loads(Path(CACHE).read_text(encoding='utf-8')) if os.path.exists(CACHE) else {}
    for f in sorted(imgs):
        if not os.path.exists(f):
            continue
        key = f + '@' + str(int(os.path.getmtime(f)))
        if key in urls:
            urls[f] = urls[key]
            continue
        rel = os.path.relpath(f, os.path.dirname(G))
        name = IMG_PREFIX + '-' + rel.split('/', 1)[-1].replace('/', '-')
        r = call('/api/method/upload_file', '-F', 'file=@' + f + ';filename=' + name, '-F', 'is_private=' + PRIVATE, '-F', 'folder=Home')
        if 'message' not in r:
            sys.exit('upload failed %s: %s' % (f, str(r)[:300]))
        urls[f] = urls[key] = r['message']['file_url']
        Path(CACHE).write_text(json.dumps(urls, indent=0), encoding='utf-8')
    return urls

if argv[0] == 'fix':
    space = argv[1]
    import urllib.parse
    q = urllib.parse.quote(json.dumps([['route', 'like', SPACE_ROUTE + '/%']]))
    f = urllib.parse.quote(json.dumps(['name', 'title', 'route', 'is_group', 'content']))
    docs = call('/api/resource/Wiki%20Document?filters=' + q + '&fields=' + f + '&limit_page_length=500')['data']
    real = {d['title']: d for d in docs if not d['is_group']}
    for p in pages:
        if p['title'] in real:
            p['route'] = real[p['title']]['route']
        else:
            problems.append('no wiki doc for ' + p['title'])
    urls = upload_images()
    changed = [(p, body_for(p, urls)) for p in pages if p['title'] in real]
    changed = [(p, b) for p, b in changed if b.strip() != (real[p['title']]['content'] or '').strip()]
    print('problems:', problems[:10], '| pages to update:', len(changed))
    if len(argv) > 2 and argv[2] == 'go' and changed:
        cr_name = os.environ.get('CR_NAME')
        if not cr_name:
            cr = call('/api/method/%s.create_change_request' % CR, '-X', 'POST', '--data-urlencode', 'wiki_space=' + space,
                      '--data-urlencode', 'title=' + CR_TITLE + ': update')['message']
            cr_name = cr['name'] if isinstance(cr, dict) else cr
        tree = call('/api/method/%s.get_cr_tree?name=%s' % (CR, cr_name))['message']
        ver = tree['operation_version']
        keymap = {}
        def walk(nodes):
            for n in nodes:
                keymap[n['document_name']] = n['doc_key']
                walk(n.get('children') or [])
        walk(tree['children'])
        ops = [{'id': 'u%d' % i, 'type': 'update_content', 'doc_key': keymap[real[p['title']]['name']],
                'content': b} for i, (p, b) in enumerate(changed)]
        res = call('/api/method/%s.apply_cr_operations' % CR, '-X', 'POST', '-H', 'Content-Type: application/json',
                   '--data-binary', '@-', data=json.dumps({'name': cr_name, 'base_version': ver, 'operations': ops}))
        res = res.get('message', res)
        print('CR', cr_name, '| ok:', res.get('ok'), '| error:', str(res.get('error'))[:300])
    sys.exit(0)

if argv[0] == 'plan':
    print('sections:', len(sections), '| pages:', len(pages), '| images referenced:', len(imgs), '| missing images:', len(missing_imgs))
    for s in sections:
        print('  ', s, '->', sum(1 for p in pages if p['section'] == s))
    print('pages not listed in README:', not_in)
    for p in pages[:4] + pages[-2:]:
        print('  /' + p['route'])
    for p in pages:
        if 'route' in p:
            body_for(p, {f: 'X' for f in imgs})
    print('problems:', len(problems))
    for x in problems[:40]:
        print('  ', x)
    for x in missing_imgs[:10]:
        print('   MISSING IMG', x)
    sys.exit(0)

space = argv[1]
urls = upload_images()
print('images uploaded/cached:', len(urls))

bodies = {p['file']: body_for(p, urls) for p in pages}
if problems:
    print('problems:', problems[:20])

cr = call('/api/method/%s.create_change_request' % CR, '-X', 'POST', '--data-urlencode', 'wiki_space=' + space,
          '--data-urlencode', 'title=' + CR_TITLE)['message']
cr_name = cr['name'] if isinstance(cr, dict) else cr
tree = call('/api/method/%s.get_cr_tree?name=%s' % (CR, cr_name))['message']
root, ver = tree['root_group'], tree['operation_version']
ops = []
for si, s in enumerate(sections):
    ops.append({'id': 's%d' % si, 'type': 'create_node', 'temp_key': 'tmp-s%d' % si, 'parent_key': root,
                'title': s, 'is_group': True, 'is_published': True, 'order_index': si})
for i, p in enumerate(pages):
    ops.append({'id': 'p%d' % i, 'type': 'create_node', 'temp_key': 'tmp-p%d' % i,
                'parent_key': 'tmp-s%d' % sections.index(p['section']), 'title': p['title'],
                'is_group': False, 'is_published': True, 'content': bodies[p['file']], 'order_index': i})
payload = json.dumps({'name': cr_name, 'base_version': ver, 'operations': ops})
res = call('/api/method/%s.apply_cr_operations' % CR, '-X', 'POST', '-H', 'Content-Type: application/json',
           '--data-binary', '@-', data=payload)
res = res.get('message', res)
print('CR', cr_name, '| ok:', res.get('ok'), '| version:', res.get('current_version'), '| error:', res.get('error'),
      '| sections:', len(sections), '| pages:', len(pages))


# ---- fix mode (appended): rewrite links with the wiki's real routes and update changed pages ----
