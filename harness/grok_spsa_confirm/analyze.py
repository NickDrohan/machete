#!/usr/bin/env python3
import collections, json, math, statistics, sys
from pathlib import Path
H = Path(__file__).resolve().parent
R = H.parent
sys.path.insert(0, str(H))
sys.dont_write_bytecode = True
from prepare import load, check, key, canon, sha

cfg = json.loads((H / 'config.json').read_text())
book = load(H / 'confirm_8moves.epd')

def read(d):
    return [json.loads(p.read_text()) for p in sorted((d).glob('*.json'))]

new = read(H / 'games')
old8 = read(R / 'spsa/verify-8moves')
oldb = read(R / 'spsa/verify-balanced')
old = old8 + oldb

def score(e):
    return 1 / (1 + 10 ** (-e / 400))

def elo(s):
    s = min(max(s, 1e-9), 1 - 1e-9)
    return -400 * math.log10(1 / s - 1)

def stats(rs):
    n = len(rs)
    x = [r['pair'] / 2 for r in rs]
    m = statistics.mean(x)
    v = statistics.variance(x)
    se = math.sqrt(v / n)
    lo, hi = m - 1.96 * se, m + 1.96 * se
    gs = [g for r in rs for g in r['games']]
    w = sum(g['score_a'] == 1 for g in gs)
    d = sum(g['score_a'] == .5 for g in gs)
    l = sum(g['score_a'] == 0 for g in gs)
    p = collections.Counter(r['pair'] for r in rs)
    s0, s1 = score(0), score(5)
    pv = sum((a - m) ** 2 for a in x) / n
    llr = n * (s1 - s0) * (2 * m - s0 - s1) / (2 * pv)
    return dict(pairs=n, games=len(gs), wins=w, draws=d, losses=l,
                draw_rate=d/len(gs), score=m, score_ci=[lo, hi],
                elo=elo(m), elo_ci=[elo(lo), elo(hi)],
                pentanomial=[p[k] for k in [0, .5, 1, 1.5, 2]],
                llr_0_5=llr,
                flags=sum(g['why'] == 'flag' for g in gs),
                white_score=statistics.mean(g['score_a'] for g in gs if g['a_white']),
                black_score=statistics.mean(g['score_a'] for g in gs if not g['a_white']))

partial = '--partial' in sys.argv
if not partial:
    assert [r['index'] for r in new] == list(range(184))
    assert len(old8) == 130 and len(oldb) == 100
for r in new:
    assert r['fen'] == book[r['index']]
for r in new + old:
    assert r['optA'] == cfg['tuned'] and r['optB'] == cfg['defaults']
    assert r['tc'] == [15000, 150]
    assert [g['a_white'] for g in r['games']] == [True, False]
    assert r['pair'] == sum(g['score_a'] for g in r['games'])

excluded = {p.name: p for p in (H / 'excluded').glob('*.epd')}
overlap = check([r['fen'] for r in new], excluded)
assert all(v['overlap_including_color_mirrors'] == 0 for v in overlap.values())
allopen = [canon(r['fen']) for r in new + old]
assert len(set(allopen)) == len(allopen)

res = dict(status='partial: stopped manually at the end of the session', planned_pairs=600, config_commit=cfg['config_commit'], new=stats(new), previous=stats(old),
           combined=stats(old + new),
           sprt=dict(elo0=0, elo1=5, alpha=.05, beta=.05,
                     lower=math.log(.05/.95), upper=math.log(.95/.05),
                     method='pentanomial normal approximation, as in harness/penta_replay.py',
                     stopping='planned fixed sample, stopped early; combined analysis includes the earlier 230 pairs'),
           overlap_checks=overlap)
print(json.dumps(res, indent=2))
if not partial:
    (H / 'confirmation.json').write_text(json.dumps(res, indent=2) + '\n')
    with open(H / 'confirmation-games.jsonl', 'w') as f:
        for name, rs in [('previous-verify-8moves', old8), ('previous-verify-balanced', oldb), ('confirmation', new)]:
            for r in rs:
                f.write(json.dumps(dict(source=name, index=r['index'], fen=r['fen'], tc=r['tc'],
                                        games=r['games'], pair=r['pair'])) + '\n')
