#!/usr/bin/env python3
import hashlib, json, random, shutil
from pathlib import Path
import chess, chess.pgn

H = Path(__file__).resolve().parent
R = H.parent
S = R / 'spsa'
SEED = 97945731
COUNT = 600

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def norm(fen):
    parts = fen.strip().split()
    b = chess.Board(' '.join(parts[:4]) + ' 0 1')
    return b

def key(fen):
    b = norm(fen)
    return ' '.join(b.fen(en_passant='legal').split()[:4])

def canon(fen):
    b = norm(fen)
    a = ' '.join(b.fen(en_passant='legal').split()[:4])
    m = ' '.join(b.mirror().fen(en_passant='legal').split()[:4])
    return min(a, m)

def load(p):
    return [l.strip() for l in Path(p).read_text().splitlines() if l.strip() and not l.startswith('#')]

def check(book, old):
    keys = [key(x) for x in book]
    cs = {canon(x) for x in book}
    out = {}
    for name, p in old.items():
        prev = load(p)
        out[name] = dict(book_positions=len(prev), sha256=sha(p),
                         overlap=len(set(keys) & {key(x) for x in prev}),
                         overlap_including_color_mirrors=len(cs & {canon(x) for x in prev}))
    return out

if __name__ == '__main__':
    old = {n: S / n for n in ['tune_8moves.epd', 'verify_8moves.epd', 'verify_balanced.epd']}
    excluded = set()
    for p in old.values():
        excluded.update(canon(x) for x in load(p))
    candidates = {}
    with open(S / '8moves_v3.pgn') as f:
        while True:
            g = chess.pgn.read_game(f)
            if g is None:
                break
            b = g.end().board()
            if b.is_game_over() or not b.is_valid():
                continue
            fen = b.fen()
            c = canon(fen)
            if c not in excluded and c not in candidates:
                candidates[c] = fen
    chosen = random.Random(SEED).sample(list(candidates.values()), COUNT)
    path = H / 'confirm_8moves.epd'
    path.write_text(''.join(x + '\n' for x in chosen))
    result = check(load(path), old)
    for v in result.values():
        assert v['overlap'] == 0 and v['overlap_including_color_mirrors'] == 0
    assert len({canon(x) for x in chosen}) == COUNT

    pkg = R / 'rc3/Machete-0.7.4-rc.3'
    t = json.loads((R / 'r6-final/repo/harness/grok_spsa/tuned.json').read_text())
    cfg = dict(config_commit='979457e1277f66c6819b5c2ff7e6140751bdb6eb',
               tuned=t['tuned'], defaults=t['defaults'], pairs=COUNT, workers=6,
               base_ms=15000, inc_ms=150, seed=SEED, threads=1, hash_mb=16,
               engine_sha256=sha(pkg / 'machete-linux-x86_64'),
               net_sha256=sha(pkg / 'machete.nnue'), book_sha256=sha(path))
    assert cfg['engine_sha256'] == 'adcbe0149ebd4a9d4f8decb0dfeff194c94319c493f3ae905739250266779fa5'
    assert cfg['net_sha256'] == '8c5e981711b8501156f37aca1180be274b791b6124c24fafae5d17f4906680b8'
    (H / 'config.json').write_text(json.dumps(cfg, indent=2) + '\n')
    (H / 'excluded').mkdir(exist_ok=True)
    for n, p in old.items():
        shutil.copy2(p, H / 'excluded' / n)
    report = dict(source='8moves_v3.pgn', source_sha256=sha(S / '8moves_v3.pgn'),
                  seed=SEED, eligible_positions=len(candidates), selected=COUNT,
                  unique=len({key(x) for x in chosen}), book_sha256=sha(path), checks=result)
    (H / 'overlap.json').write_text(json.dumps(report, indent=2) + '\n')
    shutil.copy2(S / 'spsa_driver.py', H / 'spsa_driver.py')
    (H / 'games').mkdir(exist_ok=True)
    print(json.dumps(dict(overlap=report, config=cfg), indent=2))
