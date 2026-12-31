#!/usr/bin/env python3
"""Checks roster.json and version.json before they are published.   python3 tools/check.py"""
import json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); L = lambda n: json.load(open(os.path.join(R, n), encoding='utf-8'))
ros, ver, P = L('roster.json'), L('version.json'), {p['index']: p for p in L('players.json')['players']}
FA = 'Free agents'; teams = {p['team'] for p in P.values()}; bad = []; warn = []; size = {t: sum(p['team'] == t for p in P.values()) for t in teams}; ids = set(); mv = it = 0; at = {i: p['team'] for i, p in P.items()}; done = []
def E(t): bad.append(t)
if ros.get('format') != 1 or ver.get('format') != 1: E('format must stay 1')
if len(ros['trades']) > 64: E('more than 64 trades')
for t in sorted(ros['trades'], key=lambda t: t.get('date', '')):      # the same date: in the order of the file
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
        if at[p['index']] != m.get('from'): E('%s: "from" must be %s, where he is before this trade' % (w, at[p['index']]))
        if m.get('to') not in teams or m.get('to') == FA == m.get('from'): E(w + ': "to"')
        elif m['to'] == m.get('from') and (m.get('number') is None or any(k in m for k in ('starter', 'minutes', 'replaces'))): E(w + ': stays in his team: only a new "number", no line-up')
        else: at[p['index']] = m['to']; done.append((w, m))
        if m.get('starter', True) not in (True, False) or not isinstance(m.get('starter', True), bool): E(w + ': starter is true or false')
        x = m.get('minutes')
        if x is not None and not (isinstance(x, int) and 0 <= x <= 48): E(w + ': minutes 0 to 48')
        x = m.get('replaces')
        if x is not None and x not in P: E(w + ': replaces is the index of a player')
        if m.get('to') == FA and any(k in m for k in ('starter', 'minutes', 'replaces')): E(w + ': waived, no line-up')
        if m.get('from') == FA and not any(k in m for k in ('starter', 'minutes', 'replaces')): warn.append(w + ': signed, without "minutes" he does not play')
        n = m.get('number')
        if n is not None and not (isinstance(n, int) and 0 <= n <= 99): E(w + ': number')
        if len(m['name']) > 35 or not m['name'].isascii(): E(w + ': name longer than 35 or not plain ASCII')
        if p['name'].split()[-1].lower() not in m['name'].lower(): warn.append('%s: base roster calls him %s #%s %s' % (w, p['name'], p['number'], p['team']))
    for x in t.get('items', []):
        it += 1
        if x.get('to') not in teams or not x.get('text') or len(x['text']) > 43 or not x['text'].isascii(): E('%s: item %s' % (i, x))
if mv > 240 or it > 128: E('too many moves or items')
size = {t: sum(x == t for x in at.values()) for t in teams}
for w, m in done:
    x = m.get('replaces')
    if x in P and at[P[x]['index']] != m['to']: E('%s: replaces %s, who is not in %s' % (w, P[x]['name'], m['to']))
for t, n in size.items():
    if t == FA: continue
    if n > 20: E('%s would have %d players, 20 at most' % (t, n))
    if n < 13: warn.append('%s would have %d players' % (t, n))
print('trades %d, players %d, items %d, list version %s of %s' % (len(ros['trades']), mv, it, ver['version'], ver['date']))
for x in warn: print('LOOK:', x)
for x in bad: print('WRONG:', x)
print('NOT OK' if bad else 'OK'); sys.exit(bool(bad))
