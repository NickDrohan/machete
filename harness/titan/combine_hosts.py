"""Aggregate two disjoint, swapped-color match directories for the same models."""
import argparse
import json
from pathlib import Path

import numpy as np


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(root):
    data = json.loads((root / 'results.json').read_text())
    require(data['complete'] and data['pairs'] == len(data['paired']) and
            data['games'] == 2 * data['pairs'] == sum(data['wdl']), 'incomplete run')
    require(sum(data['paired'].values()) / data['pairs'] == data['score'], 'score mismatch')
    require((data['wdl'][0] + 0.5 * data['wdl'][1]) / data['games'] == data['score'],
            'WDL mismatch')
    settings = json.loads((root / 'settings.json').read_text())
    openings = settings.pop('openings')
    require(settings == data['settings'] and set(data['paired']) == set(openings),
            'inconsistent settings')
    boards = {' '.join(fen.split()[:4]) for fen in openings.values()}
    require(len(boards) == data['pairs'], 'duplicate start')
    return data, boards


def combine(mac, laptop, dest):
    data, boards = zip(*map(read, (mac, laptop)))
    require(not boards[0].intersection(boards[1]), 'overlapping starts')
    a, b = [d['settings'] for d in data]
    for key in ('base', 'inc', 'hash', 'nodes', 'seed', 'book', 'exclude', 'chess'):
        require(a[key] == b[key], 'different ' + key)
    for i in range(2):
        for key in ('name', 'options', 'net_sha'):
            require(a['players'][i][key] == b['players'][i][key], 'different ' + key)
    rng = np.random.default_rng(641223)
    samples = np.zeros(50000)
    wdl = np.zeros(3, dtype=int)
    hosts = {}
    dest.mkdir(parents=True, exist_ok=False)
    for label, d, folder in zip(('mac', 'laptop'), data, (mac, laptop)):
        values, freq = np.unique(list(d['paired'].values()), return_counts=True)
        samples += rng.multinomial(d['pairs'], freq / d['pairs'], size=len(samples)) @ values
        wdl += d['wdl']
        record = {k: d[k] for k in ('games', 'wdl', 'score', 'ci', 'flags', 'termination',
                                    'telemetry', 'paired', 'identity')}
        record['engines'] = {s['name']: s['engine_sha'] for s in d['settings']['players']}
        record['workers'] = len(d['settings']['cores'])
        hosts[label] = record
        pgn = (folder / 'games.pgn').read_text()
        require(pgn.count('[Event ') == d['games'], 'missing games')
        pgn = pgn.replace('[Event "Machete 0.6.4b panel"]', '[Event "Machete paired match"]')
        for old in ('Offline', 'Runpod'):
            pgn = pgn.replace('[Site "' + old + '"]', '[Site "' + label + '"]')
        (dest / (label + '.pgn')).write_text(pgn.rstrip() + '\n')
    result = dict(wdl=wdl.tolist(), score=float((wdl[0]+0.5*wdl[1])/wdl.sum()),
                  ci=np.quantile(samples / (wdl.sum()/2), [.025,.975]).tolist(),
                  base=a['base'], inc=a['inc'], hash=a['hash'], book=a['book'],
                  networks={s['name']: s['net_sha'] for s in a['players']}, hosts=hosts)
    (dest / 'summary.json').write_text(json.dumps(result, indent=2)+'\n')
    print(result['wdl'], result['score'], result['ci'])
    for k, v in hosts.items():
        print(k, v['wdl'], v['score'], v['ci'], v['flags'],
              {n: t['reported_nps'] for n, t in v['telemetry'].items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('mac', 'laptop', 'dest'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    combine(args.mac, args.laptop, args.dest)
