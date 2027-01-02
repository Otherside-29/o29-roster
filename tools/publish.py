#!/usr/bin/env python3
"""Publishes ONE part of this repo without touching the other one. Two robots write here:
     python3 tools/publish.py roster    -m "message"     Claude: roster.json (and players.json)
     python3 tools/publish.py portraits -m "message"     GPT:    portraits/ and every key of version.json that begins with "portraits"
   Add --dry to see it without publishing.
version.json belongs to both. It is always taken fresh from GitHub: version + 1 and date of today (Manila), the keys of the other one stay as they are there.
If the other one publishes in the same moment, GitHub refuses the second push; it is then made again on top of the newest state. Nothing is ever forced, your folder is not changed.
Without a real change nothing is published and the version stays.
portraits: if roster.json or players.json changed on GitHub since this folder was pulled, nothing is published, also if it happens in the last second.
Exit code: 0 published or nothing new, 3 the portraits have to be made again from newer roster data, 1 something else."""
import argparse, datetime, json, os, subprocess, sys, tempfile, time
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
a = argparse.ArgumentParser(); a.add_argument('part', choices=('roster', 'portraits')); a.add_argument('-m', required=True); a.add_argument('--dry', action='store_true'); a.add_argument('--branch', default='main'); a = a.parse_args()
def git(*c, data=None, ok=True, env=None):
    r = subprocess.run(['git', '-C', R, *c], input=data, capture_output=True, env={**os.environ, **(env or {})})
    if ok and r.returncode: sys.exit('git %s: %s' % (c[0], r.stderr.decode(errors='replace').strip()[-300:]))
    return r
out = lambda *c, **k: git(*c, **k).stdout.decode().strip()
blob = lambda b: out('hash-object', '-w', '--stdin', data=b)
mine = lambda p: open(os.path.join(R, p), 'rb').read()
there = lambda rev, p: (lambda r: r.stdout if r.returncode == 0 else None)(git('show', '%s:%s' % (rev, p), ok=False))
if a.part == 'roster' and subprocess.run([sys.executable, os.path.join(R, 'tools', 'check.py')]).returncode: sys.exit('check.py is not OK: nothing published')
base = out('rev-parse', 'HEAD'); up = 'origin/' + a.branch
for turn in range(6):
    git('fetch', '-q', 'origin', a.branch); tip = out('rev-parse', up); new = {}
    ver = json.loads(there(tip, 'version.json')); was = json.dumps(ver, sort_keys=True)
    if a.part == 'roster':
        for p in ('roster.json', 'players.json'):
            if there(tip, p) != there(base, p): sys.exit(p + ' was changed on GitHub since this folder was pulled: pull, make the change again')
            if mine(p) != there(tip, p): new[p] = mine(p)
    else:
        have = {p for p in out('ls-tree', '-r', '--name-only', tip, 'portraits').split('\n') if p}; want = set()
        for d, _, fs in os.walk(os.path.join(R, 'portraits')): want |= {os.path.relpath(os.path.join(d, f), R).replace(os.sep, '/') for f in fs}
        old = {p for p in out('ls-tree', '-r', '--name-only', base, 'portraits').split('\n') if p}
        if {p: out('rev-parse', '%s:%s' % (tip, p)) for p in have} != {p: out('rev-parse', '%s:%s' % (base, p)) for p in old}: sys.exit('portraits/ was changed on GitHub since this folder was pulled: pull, make the change again')
        for p in want: 
            if mine(p) != there(tip, p): new[p] = mine(p)
        for p in have - want: new[p] = None
        for p in ('roster.json', 'players.json'):                              # the portraits were made from these: they must still be the newest
            if there(tip, p) != there(base, p) or mine(p) != there(base, p): print(p + ' is not the newest any more: nothing published. Pull, make the portraits again from the new data, publish again'); sys.exit(3)
        my = json.loads(mine('version.json')); ver = {k: v for k, v in ver.items() if not k.startswith('portraits')}; ver.update({k: v for k, v in my.items() if k.startswith('portraits')})
    if not new and json.dumps(ver, sort_keys=True) == was: print('nothing new, not published'); sys.exit(0)
    ver['version'] = json.loads(was)['version'] + 1; ver['date'] = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=8)).strftime('%Y-%m-%d'); new['version.json'] = (json.dumps(ver, indent=2, ensure_ascii=False) + '\n').encode()
    print('version %d: %s' % (ver['version'], ', '.join(('- ' if new[p] is None else '') + p for p in sorted(new))))
    if a.dry: sys.exit(0)
    with tempfile.TemporaryDirectory() as t:
        e = {'GIT_INDEX_FILE': os.path.join(t, 'i')}; git('read-tree', tip, env=e)
        for p, b in new.items(): git('update-index', '--force-remove', p, env=e) if b is None else git('update-index', '--add', '--cacheinfo', '100644,%s,%s' % (blob(b), p), env=e)
        c = out('commit-tree', out('write-tree', env=e), '-p', tip, '-m', '%s (version %d)' % (a.m, ver['version']))
    r = git('push', '-q', 'origin', '%s:refs/heads/%s' % (c, a.branch), ok=False)
    if r.returncode == 0: git('fetch', '-q', 'origin', a.branch); print('published', c[:7]); sys.exit(0)
    msg = r.stderr.decode(errors='replace')
    if not any(w in msg for w in ('fetch first', 'non-fast-forward', 'stale info', 'cannot lock ref', 'failed to update ref')): sys.exit('push refused: ' + msg.strip()[-300:])
    print('the other one was faster, again'); time.sleep(2 + 3 * turn)
sys.exit('not published after 6 tries')
