#!/usr/bin/env python3
"""Checks roster.json and version.json before they are published.   python3 tools/check.py"""
import json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); L = lambda n: json.load(open(os.path.join(R, n), encoding='utf-8'))
ros, ver, P = L('roster.json'), L('version.json'), {p['index']: p for p in L('players.json')['players']}
teams = {p['team'] for p in P.values()}; bad = []; warn = []; size = {t: sum(p['team'] == t for p in P.values()) for t in teams}; ids = set(); last = {}; mv = it = 0
def E(t): bad.append(t)
if ros.get('format') != 1 or ver.get('format') != 1: E('format must stay 1')
if len(ros['trades']) > 64: E('more than 64 trades')
for t in ros['trades']:
    i = t.get('id', '?')
    if i in ids: E('%s: id twice' % i)
    ids.add(i)
    if t.get('status') not in ('official', 'reported'): E('%s: status' % i)
    if not re.fullmatch(r'20\d\d-\d\d-\d\d', t.get('date', '')): E('%s: date' % i)
    if not t.get('moves'): E('%s: no players' % i)
    for m in t.get('moves', []):
        mv += 1; w = '%s: %s' % (i, m.get('name')); p = P.get(m.get('index'))
        if not p: E(w + ': index not in players.json'); continue
        if p['uid'] != m.get('uid'): E('%s: uid is %s' % (w, p['uid']))
        if p['team'] != m.get('from'): E('%s: "from" must be his team in the base roster, %s (also when he is traded a second time)' % (w, p['team']))
        if m.get('to') not in teams or m.get('to') == m.get('from'): E(w + ': "to"')
        n = m.get('number')
        if n is not None and not (isinstance(n, int) and 0 <= n <= 99): E(w + ': number')
        if len(m['name']) > 35 or not m['name'].isascii(): E(w + ': name longer than 35 or not plain ASCII')
        if p['name'].split()[-1].lower() not in m['name'].lower(): warn.append('%s: base roster calls him %s #%s %s' % (w, p['name'], p['number'], p['team']))
        last[p['index']] = (m['from'], m['to'], n, m['name'])
    for x in t.get('items', []):
        it += 1
        if x.get('to') not in teams or not x.get('text') or len(x['text']) > 43 or not x['text'].isascii(): E('%s: item %s' % (i, x))
if mv > 240 or it > 128: E('too many moves or items')
for a, b, n, nm in last.values(): size[a] -= 1; size[b] += 1
for t, n in size.items():
    if n > 20: E('%s would have %d players, 20 at most' % (t, n))
    if n < 13: warn.append('%s would have %d players' % (t, n))
print('trades %d, players %d, items %d, list version %s of %s' % (len(ros['trades']), mv, it, ver['version'], ver['date']))
for x in warn: print('LOOK:', x)
for x in bad: print('WRONG:', x)
print('NOT OK' if bad else 'OK'); sys.exit(bool(bad))
