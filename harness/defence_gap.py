#!/usr/bin/env python3
"""Measure a UCI engine's score gap against Stockfish 19, by reference-eval bucket.

Prepare a held-out suite (JSONL):
  python harness/defence_gap.py prepare --input positions.jsonl --stockfish /path/to/stockfish --out suite.jsonl
  Input rows need a FEN ("fen") or a list of UCI moves from the start ("hist").
  Optional "group" keeps correlated positions together for bootstrap intervals.

Score a candidate:
  python harness/defence_gap.py score --suite harness/defence_gap_suite.jsonl \
      --engine /path/to/machete --net /path/to/candidate.nnue --nodes 50000,200000 \
      --out candidate.json --baseline rc3.json

Machete-only check (no Stockfish at all):
  python harness/defence_gap.py self --suite positions.jsonl --engine /path/to/machete       --net /path/to/candidate.nnue --nodes 50000,200000 --deep-nodes 1000000 --out self.json
  Gap = shallow score - deep score of the same engine; buckets use the deep score.

All scores are centipawns from the side to move's perspective.
Gap = candidate score - Stockfish score; positive means the candidate is more optimistic.
Buckets are defined only by Stockfish. No position is dropped because of the candidate's score.
"""
import argparse, concurrent.futures, gzip, hashlib, json, math, os, queue
import random, statistics, subprocess, sys, threading, time
from pathlib import Path

BUCKETS = [
    ("below -600", -math.inf, -600),
    ("-600 to -250", -600, -250),
    ("-250 to -150", -250, -150),
    ("-150 to -100", -150, -100),
    ("-100 to +100", -100, 100),
    ("+100 to +250", 100, 250),
    ("+250 and above", 250, math.inf),
]
CLIP = 1000

def read_rows(path):
    p = Path(path)
    op = gzip.open if p.suffix == ".gz" else open
    with op(p, "rt", encoding="utf-8") as f:
        text = f.read()
    if text.lstrip().startswith("["):
        return json.loads(text)
    return [json.loads(l) for l in text.splitlines() if l.strip()]

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

class Engine:
    def __init__(self, path, options=None, net=None, net_option="EvalFile", hash_mb=32, timeout=120):
        self.path = str(Path(path).resolve())
        cwd = str(Path(self.path).parent)
        self.timeout = timeout
        self.p = subprocess.Popen([self.path], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                                  errors="replace", bufsize=1, cwd=cwd)
        self.q = queue.Queue()
        threading.Thread(target=self._read, daemon=True).start()
        try:
            self.send("uci")
            lines = self.wait("uciok")
            self.name = next((l[8:] for l in lines if l.startswith("id name ")), Path(path).name)
            self.options = {}
            for l in lines:
                if l.startswith("option name ") and " type " in l:
                    self.options[l[12:].split(" type ", 1)[0]] = l
            # Keep stdin open throughout: Machete RC3 stops early if stdin reaches EOF.
            wanted = {"Threads": 1, "Hash": hash_mb, "Ponder": "false"}
            for k, v in {"Variety": 0, "Contempt": 0, "Repertoire": 0, "MultiPV": 1}.items():
                if k in self.options:
                    wanted[k] = v
            if net:
                wanted[net_option] = str(Path(net).resolve())
            wanted.update(options or {})
            for k, v in wanted.items():
                if k not in self.options:
                    raise ValueError(f"{self.name} does not support UCI option {k}")
                self.send(f"setoption name {k} value {v}")
            self.send("isready")
            self.wait("readyok")
        except BaseException:
            self.close()
            raise

    def _read(self):
        try:
            for l in self.p.stdout:
                self.q.put(l.strip())
        finally:
            self.q.put(None)

    def send(self, s):
        self.p.stdin.write(s + "\n")
        self.p.stdin.flush()

    def wait(self, token):
        out = []
        end = time.monotonic() + self.timeout
        while True:
            try:
                l = self.q.get(timeout=max(0.001, end - time.monotonic()))
            except queue.Empty:
                raise TimeoutError(f"{getattr(self, 'name', self.path)} timed out waiting for {token}")
            if l is None:
                raise RuntimeError(f"engine exited: {out[-10:]}")
            out.append(l)
            if l == token or l.startswith(token + " "):
                return out

    def search(self, row, nodes):
        if row.get("hist"):
            cmd = "position startpos moves " + " ".join(row["hist"])
        elif row.get("fen"):
            cmd = "position fen " + row["fen"]
        else:
            raise ValueError("position needs fen or hist")
        self.send("ucinewgame")
        self.send(cmd)
        self.send(f"go nodes {nodes}")
        lines = self.wait("bestmove")
        last = None
        for l in lines:
            t = l.split()
            if not t or t[0] != "info" or "score" not in t or "pv" not in t:
                continue
            if "lowerbound" in t or "upperbound" in t:
                continue
            if "multipv" in t and t[t.index("multipv") + 1] != "1":
                continue
            i = t.index("score")
            kind, v = t[i + 1], int(t[i + 2])
            last = {
                "cp": v if kind == "cp" else (10000 if v > 0 else -10000),
                "mate": v if kind == "mate" else None,
                "depth": int(t[t.index("depth") + 1]) if "depth" in t else None,
                "move": t[t.index("pv") + 1],
            }
        if last is None:
            raise RuntimeError(f"no score for position {row.get('id')}: {lines[-10:]}")
        parts = lines[-1].split()
        if len(parts) > 1:
            last["best"] = parts[1]
        return last

    def close(self):
        try:
            if self.p.poll() is None:
                try:
                    self.send("quit")
                    self.p.wait(timeout=2)
                except Exception:
                    self.p.kill()
                    self.p.wait()
        finally:
            for f in (self.p.stdin, self.p.stdout):
                try:
                    f.close()
                except Exception:
                    pass

def bucket(cp):
    for name, lo, hi in BUCKETS:
        if lo <= cp < hi:
            return name
    raise ValueError(cp)

def clip(x):
    return max(-CLIP, min(CLIP, x))

def parse_options(items):
    out = {}
    for item in items or []:
        if "=" not in item:
            raise SystemExit(f"--option needs NAME=VALUE, got {item!r}")
        k, v = item.split("=", 1)
        out[k] = v
    return out

def run(rows, path, nodes, workers, options=None, net=None, net_option="EvalFile", hash_mb=32, timeout=120):
    if workers < 1:
        raise SystemExit("--workers must be at least 1")
    jobs = [(i, n) for i in range(len(rows)) for n in nodes]
    q = queue.Queue()
    for j in jobs:
        q.put(j)
    results = [{str(n): None for n in nodes} for _ in rows]
    names = set()
    lock = threading.Lock()
    done = [0]
    stop = threading.Event()

    def worker():
        e = Engine(path, options, net, net_option, hash_mb, timeout)
        try:
            with lock:
                names.add(e.name)
            while not stop.is_set():
                try:
                    i, n = q.get_nowait()
                except queue.Empty:
                    break
                try:
                    res = e.search(rows[i], n)
                except BaseException:
                    stop.set()
                    raise
                with lock:
                    results[i][str(n)] = res
                    done[0] += 1
                    if done[0] % 50 == 0 or done[0] == len(jobs):
                        print(f"{done[0]}/{len(jobs)} searches", file=sys.stderr, flush=True)
        finally:
            e.close()

    with concurrent.futures.ThreadPoolExecutor(max_workers=min(workers, max(1, len(jobs)))) as pool:
        fs = [pool.submit(worker) for _ in range(min(workers, max(1, len(jobs))))]
        for f in fs:
            f.result()
    return results, sorted(names)

def interval(items, fn=None, samples=1000):
    """Bootstrap whole groups (normally opening pairs), not individual positions."""
    fn = fn or mean
    groups = {}
    for group, value in items:
        groups.setdefault(group, []).append(value)
    keys = sorted(groups)
    flat = [v for _, v in items]
    if not flat:
        return None, None, None
    center = fn(flat)
    if len(keys) < 2:
        return center, None, None
    rng = random.Random(31)
    vals = []
    for _ in range(samples):
        sample = []
        for k in rng.choices(keys, k=len(keys)):
            sample.extend(groups[k])
        vals.append(fn(sample))
    vals.sort()
    return center, vals[int(.025 * (len(vals) - 1))], vals[int(.975 * (len(vals) - 1))]

def mean(xs):
    return sum(xs) / len(xs)

def fmt(x):
    return "n/a" if x is None else f"{x:+.1f}"

def ci(t):
    c, lo, hi = t
    if c is None:
        return "n/a"
    return fmt(c) if lo is None else f"{fmt(c)} [{fmt(lo)}, {fmt(hi)}]"

def position_key(row):
    return json.dumps([row.get("hist") or row.get("fen"), row.get("fen")], separators=(",", ":"))

def prepare(a):
    rows = read_rows(a.input)
    if not rows:
        raise SystemExit("input is empty")
    normalized = []
    seen = set()
    for i, r in enumerate(rows):
        x = {"id": str(r.get("id", i)), "group": str(r.get("group", r.get("id", i)))}
        if r.get("hist"):
            x["hist"] = r["hist"]
        if r.get("fen"):
            x["fen"] = r["fen"]
        if "hist" not in x and "fen" not in x:
            raise SystemExit(f"row {i} needs fen or hist")
        key = " ".join(x["fen"].split()[:4]) if "fen" in x else " ".join(x["hist"])
        if key in seen:
            continue
        seen.add(key)
        normalized.append(x)
    res, names = run(normalized, a.stockfish, [a.sf_nodes], a.workers, hash_mb=64, timeout=a.timeout)
    if not any("stockfish 19" in n.lower() for n in names) and not a.allow_other_reference:
        raise SystemExit(f"expected Stockfish 19, got {names}; use --allow-other-reference to override")
    excluded = 0
    with open(a.out, "w", encoding="utf-8") as f:
        for x, r in zip(normalized, res):
            s = r[str(a.sf_nodes)]
            if s["mate"] is not None:
                excluded += 1
                continue
            x.update(sf=s["cp"], sf_best=s.get("best", s["move"]), sf_nodes=a.sf_nodes, reference=names[0])
            f.write(json.dumps(x, separators=(",", ":")) + "\n")
    print(f"wrote {len(normalized)-excluded} positions to {a.out}; excluded {excluded} reference mates")

def summarize(rows, baseline=None):
    summary = {}
    nodes = list(rows[0]["scores"])
    base = {}
    if baseline:
        for r in baseline["rows"]:
            base[r["id"]] = r
        if set(base) != {r["id"] for r in rows}:
            raise SystemExit("baseline and candidate must contain exactly the same positions")
        for r in rows:
            b = base[r["id"]]
            if position_key(b) != position_key(r) or b["sf"] != r["sf"]:
                raise SystemExit(f"baseline position or reference differs for {r['id']}")
            if not set(nodes).issubset(b["scores"]):
                raise SystemExit("baseline lacks one or more requested node counts")
    for n in nodes:
        summary[n] = {}
        for name, _, _ in BUCKETS:
            sel = [r for r in rows if bucket(r["sf"]) == name]
            if not sel:
                continue
            gaps = [clip(r["scores"][n]["cp"]) - clip(r["sf"]) for r in sel]
            raw = [r["scores"][n]["cp"] - r["sf"] for r in sel]
            nonmate = [r["scores"][n]["cp"] - r["sf"] for r in sel if r["scores"][n].get("mate") is None]
            d = {
                "n": len(sel),
                "mean_gap": interval([(r["group"], g) for r, g in zip(sel, gaps)]),
                "median_gap": statistics.median(gaps),
                "mae": mean([abs(g) for g in gaps]),
                "raw_mean_nonmate": mean(nonmate) if nonmate else None,
                "candidate_mates": len(sel) - len(nonmate),
                "optimistic_over_100": mean([g >= 100 for g in gaps]),
            }
            if baseline:
                changes = []
                mae_changes = []
                for r, g in zip(sel, gaps):
                    bg = clip(base[r["id"]]["scores"][n]["cp"]) - clip(r["sf"])
                    changes.append((r["group"], g - bg))
                    mae_changes.append((r["group"], abs(g) - abs(bg)))
                d["delta_mean_gap"] = interval(changes)
                d["delta_mae"] = interval(mae_changes)
            summary[n][name] = d
    return summary

def print_summary(summary, baseline=False):
    for n, groups in summary.items():
        print(f"\nNodes: {n}. Gap = candidate - reference, side-to-move cp; scores clipped to +/-{CLIP}.")
        head = "| Reference eval | N | Mean gap [95% CI] | Median gap | MAE | Gap >= +100 |"
        sep = "|---|---:|---:|---:|---:|---:|"
        if baseline:
            head += " Change in mean gap | Change in MAE [95% CI] |"
            sep += "---:|---:|"
        print(head)
        print(sep)
        for name, d in groups.items():
            line = f"| {name} | {d['n']} | {ci(d['mean_gap'])} | {fmt(d['median_gap'])} | {d['mae']:.1f} | {100*d['optimistic_over_100']:.1f}% |"
            if baseline:
                line += f" {ci(d['delta_mean_gap'])} | {ci(d['delta_mae'])} |"
            print(line)

def score(a):
    rows = read_rows(a.suite)
    if not rows:
        raise SystemExit("suite is empty")
    ids = set()
    for i, r in enumerate(rows):
        r.setdefault("id", str(i))
        r["id"] = str(r["id"])
        r.setdefault("group", r["id"])
        if r["id"] in ids:
            raise SystemExit(f"duplicate position id {r['id']}")
        ids.add(r["id"])
        if not isinstance(r.get("sf"), (int, float)):
            raise SystemExit(f"position {r['id']} has no cached reference score; run prepare first")
    nodes = [int(x) for x in a.nodes.split(",")]
    if not nodes or any(n <= 0 for n in nodes):
        raise SystemExit("--nodes must contain positive integers")
    baseline = json.loads(Path(a.baseline).read_text(encoding="utf-8")) if a.baseline else None
    opts = parse_options(a.option)
    start = time.monotonic()
    res, names = run(rows, a.engine, nodes, a.workers, opts, a.net, a.net_option, a.hash, a.timeout)
    outrows = [dict(r, scores=s) for r, s in zip(rows, res)]
    summary = summarize(outrows, baseline)
    result = {
        "engine": names,
        "engine_sha256": sha(a.engine),
        "net_sha256": sha(a.net) if a.net else None,
        "suite_sha256": sha(a.suite),
        "nodes": nodes,
        "options": opts,
        "clip_cp": CLIP,
        "seconds": round(time.monotonic() - start, 2),
        "summary": summary,
        "rows": outrows,
    }
    Path(a.out).write_text(json.dumps(result, indent=1), encoding="utf-8")
    print_summary(summary, baseline is not None)
    print(f"\n{len(rows)} positions in {result['seconds']:.1f} s; results: {a.out}")

def self_gap(a):
    """Machete-only check: shallow search minus deep search of the same engine, bucketed by the deep score."""
    rows = read_rows(a.suite)
    if not rows:
        raise SystemExit("suite is empty")
    ids = set()
    for i, r in enumerate(rows):
        r["id"] = str(r.get("id", i))
        r.setdefault("group", r["id"])
        if r["id"] in ids:
            raise SystemExit(f"duplicate position id {r['id']}")
        ids.add(r["id"])
    shallow = [int(x) for x in a.nodes.split(",")]
    deep = a.deep_nodes
    if not shallow or any(n <= 0 for n in shallow) or deep <= 0:
        raise SystemExit("node counts must be positive")
    if deep in shallow:
        raise SystemExit("--deep-nodes must differ from the shallow budgets")
    opts = parse_options(a.option)
    start = time.monotonic()
    res, names = run(rows, a.engine, shallow + [deep], a.workers, opts, a.net, a.net_option, a.hash, a.timeout)
    outrows = []
    for r, sc in zip(rows, res):
        outrows.append(dict(r, scores=sc, deep=sc[str(deep)]["cp"]))
    summary = {}
    for n in shallow:
        summary[str(n)] = {}
        for name, lo, hi in BUCKETS:
            sel = [r for r in outrows if lo <= r["deep"] < hi]
            if not sel:
                continue
            gaps = [clip(r["scores"][str(n)]["cp"]) - clip(r["deep"]) for r in sel]
            summary[str(n)][name] = {
                "n": len(sel),
                "mean_gap": interval([(r["group"], g) for r, g in zip(sel, gaps)]),
                "median_gap": statistics.median(gaps),
                "mae": mean([abs(g) for g in gaps]),
                "optimistic_over_100": mean([g >= 100 for g in gaps]),
            }
    result = {
        "mode": "self",
        "engine": names,
        "engine_sha256": sha(a.engine),
        "net_sha256": sha(a.net) if a.net else None,
        "suite_sha256": sha(a.suite),
        "shallow_nodes": shallow,
        "deep_nodes": deep,
        "options": opts,
        "clip_cp": CLIP,
        "seconds": round(time.monotonic() - start, 2),
        "summary": summary,
        "rows": outrows,
    }
    Path(a.out).write_text(json.dumps(result, indent=1), encoding="utf-8")
    for n, groups in summary.items():
        print(f"\nShallow {n} nodes minus deep {deep} nodes, side-to-move cp; scores clipped to +/-{CLIP}. Buckets use the deep score.")
        print("| Deep score | N | Mean gap [95% CI] | Median gap | Mean abs gap | Gap >= +100 |")
        print("|---|---:|---:|---:|---:|---:|")
        for name, dd in groups.items():
            print(f"| {name} | {dd['n']} | {ci(dd['mean_gap'])} | {fmt(dd['median_gap'])} | {dd['mae']:.1f} | {100*dd['optimistic_over_100']:.1f}% |")
    print(f"\n{len(rows)} positions in {result['seconds']:.1f} s; results: {a.out}")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare", help="score input positions once with Stockfish 19")
    p.add_argument("--input", required=True)
    p.add_argument("--stockfish", required=True)
    p.add_argument("--sf-nodes", type=int, default=200000)
    p.add_argument("--allow-other-reference", action="store_true")
    p.set_defaults(func=prepare)
    s = sub.add_parser("score", help="score an engine against cached reference evaluations")
    s.add_argument("--suite", required=True)
    s.add_argument("--engine", required=True)
    s.add_argument("--net", help="candidate network; absolute path is passed to the engine")
    s.add_argument("--net-option", default="EvalFile")
    s.add_argument("--option", action="append", default=[], help="UCI option NAME=VALUE; repeatable")
    s.add_argument("--nodes", default="50000,200000", help="comma-separated fixed node budgets")
    s.add_argument("--hash", type=int, default=32)
    s.add_argument("--baseline", help="previous score output on the same suite")
    s.set_defaults(func=score)
    g = sub.add_parser("self", help="Machete-only check: shallow search minus the same engine's deep search, no Stockfish")
    g.add_argument("--suite", required=True, help="JSONL positions; cached Stockfish scores are ignored")
    g.add_argument("--engine", required=True)
    g.add_argument("--net", help="candidate network; absolute path is passed to the engine")
    g.add_argument("--net-option", default="EvalFile")
    g.add_argument("--option", action="append", default=[], help="UCI option NAME=VALUE; repeatable")
    g.add_argument("--nodes", default="50000,200000", help="comma-separated shallow node budgets")
    g.add_argument("--deep-nodes", type=int, default=1000000)
    g.add_argument("--hash", type=int, default=32)
    g.set_defaults(func=self_gap)
    for x in (p, s, g):
        x.add_argument("--out", required=True)
        x.add_argument("--workers", type=int, default=2)
        x.add_argument("--timeout", type=float, default=120, help="seconds per UCI command")
    a = ap.parse_args()
    a.func(a)

if __name__ == "__main__":
    main()
