#!/usr/bin/env python3
"""Vote bot detector: scores every voting account for bot signals and
recounts the votes without the suspicious ones.

Same rules as index.html. Standard library only.

  python3 detector.py simulate sample.csv           # make a demo vote log
  python3 detector.py detect sample.csv             # score it
  python3 detector.py detect votes.csv --threshold 40 --out flagged.csv

CSV columns: account_id, contestant, timestamp, device_id, ip, account_created
optional:    ip_type (mobile/broadband/datacenter/vpn), is_bot (1/0)
Times are ISO 8601, e.g. 2026-12-13T20:15:04
"""
import argparse
import csv
import random
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta

# signal key: (weight, description)
SIGNALS = {
    "new":   (25, "account created < 72h before its first vote"),
    "dev":   (30, "device shared by 3+ accounts (full at 10+)"),
    "dc":    (30, "datacenter or VPN IP"),
    "crowd": (15, "IP shared by 15+ accounts (full at 45+)"),
    "reg":   (25, "gaps between votes almost identical (machine timing)"),
    "fast":  (15, "average gap between votes under 3 s"),
    "max":   (5,  "used all 10 votes"),
}


def clamp(x):
    return max(0.0, min(1.0, x))


def parse_time(s):
    return datetime.fromisoformat(s.strip().replace("Z", "+00:00")).replace(tzinfo=None)


def load(path):
    accts, votes = {}, []
    with open(path, newline="", encoding="utf-8") as f:
        rows = csv.DictReader(f)
        need = {"account_id", "contestant", "timestamp", "device_id", "ip", "account_created"}
        missing = need - set(rows.fieldnames or [])
        if missing:
            sys.exit(f"missing columns: {', '.join(sorted(missing))}")
        for n, r in enumerate(rows, start=2):
            try:
                t, cr = parse_time(r["timestamp"]), parse_time(r["account_created"])
            except ValueError:
                sys.exit(f"line {n}: cannot read time")
            a = r["account_id"]
            if a not in accts:
                b = (r.get("is_bot") or "").strip().lower()
                accts[a] = {
                    "dev": r["device_id"], "ip": r["ip"], "cr": cr,
                    "ipt": (r.get("ip_type") or "unknown").strip().lower(),
                    "bot": (b in ("1", "true")) if "is_bot" in rows.fieldnames else None,
                }
            votes.append((a, r["contestant"], t))
    return accts, votes


def score(accts, votes, enabled=None):
    enabled = enabled or set(SIGNALS)
    times = defaultdict(list)
    for a, _, t in votes:
        times[a].append(t)
    dev_n = Counter(x["dev"] for x in accts.values())
    ip_n = Counter(x["ip"] for x in accts.values())
    out = {}
    for a, x in accts.items():
        ts = sorted(times[a])
        gaps = [(ts[i] - ts[i - 1]).total_seconds() for i in range(1, len(ts))]
        mean = statistics.fmean(gaps) if gaps else 0
        cv = statistics.pstdev(gaps) / mean if gaps and mean > 0 else 1
        s = {
            "new": 1.0 if ts and (ts[0] - x["cr"]) < timedelta(hours=72) else 0.0,
            "dev": clamp((dev_n[x["dev"]] - 2) / 8),
            "dc": 1.0 if x["ipt"] in ("datacenter", "vpn") else 0.0,
            "crowd": clamp((ip_n[x["ip"]] - 15) / 30),
            "reg": clamp((0.35 - cv) / 0.25) if len(gaps) >= 3 else 0.0,
            "fast": 1.0 if len(gaps) >= 2 and mean < 3 else 0.0,
            "max": 1.0 if len(ts) >= 10 else 0.0,
        }
        total = min(100.0, sum(SIGNALS[k][0] * v for k, v in s.items() if k in enabled))
        out[a] = (total, s, len(ts))
    return out


def report(accts, votes, scores, thr, out_path=None):
    raw, kept = Counter(), Counter()
    flagged = {a for a, (sc, _, _) in scores.items() if sc >= thr}
    for a, c, _ in votes:
        raw[c] += 1
        if a not in flagged:
            kept[c] += 1
    removed = sum(raw.values()) - sum(kept.values())
    print(f"votes {sum(raw.values()):,}  accounts {len(accts):,}  threshold {thr}")
    print(f"flagged accounts {len(flagged):,}  removed votes {removed:,} "
          f"({removed / max(1, sum(raw.values())):.1%})\n")
    print(f"{'contestant':<16}{'raw':>10}{'cleaned':>10}")
    for c, n in raw.most_common():
        print(f"{c:<16}{n:>10,}{kept[c]:>10,}")
    print(f"\nraw leader: {raw.most_common(1)[0][0]}   cleaned leader: {kept.most_common(1)[0][0]}")

    if all(x["bot"] is not None for x in accts.values()):
        tp = sum(1 for a in flagged if accts[a]["bot"])
        fp = len(flagged) - tp
        fn = sum(1 for a, x in accts.items() if x["bot"] and a not in flagged)
        print(f"precision {tp / max(1, tp + fp):.1%}  recall {tp / max(1, tp + fn):.1%}  "
              f"false positives {fp}  missed bots {fn}")

    print("\nsignal hits (accounts with signal > 0.5):")
    for k, (w, d) in SIGNALS.items():
        hits = sum(1 for _, s, _ in scores.values() if s[k] > 0.5)
        print(f"  {k:<6} +{w:<3} {hits:>7,}  {d}")

    if out_path:
        with open(out_path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["account_id", "score", "votes", "device_id", "ip", *SIGNALS])
            for a in sorted(flagged, key=lambda a: -scores[a][0]):
                sc, s, nv = scores[a]
                w.writerow([a, round(sc, 1), nv, accts[a]["dev"], accts[a]["ip"],
                            *(round(s[k], 2) for k in SIGNALS)])
        print(f"\nflagged accounts written to {out_path}")


def simulate(path, humans=600, bots=300, target="Devan", mode="mixed", seed=42):
    """Write a synthetic vote log: genuine voters plus a bot farm."""
    rng = random.Random(seed)
    names = ["Anu", "Biju", "Chinnu", "Devan", "Elsa"]
    pref = [.27, .25, .19, .16, .13]
    hours = [.3, .2, .15, .1, .1, .2, .5, .8, 1, 1, 1, 1.1, 1.2, 1.1, 1, 1, 1.2, 1.5, 2, 2.6, 3, 3, 2.4, 1.2]
    start = datetime(2026, 12, 13)
    hid = lambda: "d%06x" % rng.randrange(16 ** 6)
    sess = lambda: rng.choices(range(24), hours)[0] * 3600 + rng.random() * 3600
    cgnat = [f"100.{64 + (k >> 8)}.{k & 255}.{rng.randint(1, 250)}" for k in range(500)]
    rows = []

    def add(aid, dev, ip, ipt, created, choose, t0, k, gap, bot):
        t = t0
        for _ in range(k):
            if t >= 86400:
                break
            rows.append([aid, choose(), (start + timedelta(seconds=t)).isoformat(timespec="seconds"),
                         dev, ip, (start + timedelta(seconds=created)).isoformat(timespec="seconds"), ipt, int(bot)])
            t += gap()

    prev = None
    for i in range(humans):
        if prev and rng.random() < .15:
            dev = prev[0] if rng.random() < .8 else hid()
            ip, ipt = prev[1], prev[2]
        else:
            dev, r = hid(), rng.random()
            ip, ipt = ((rng.choice(cgnat), "mobile") if r < .6 else
                       (f"117.{(i >> 16) & 255}.{(i >> 8) & 255}.{i & 255}", "broadband") if r < .99 else
                       (f"198.51.100.{rng.randint(10, 29)}", "vpn"))
        prev = (dev, ip, ipt)
        created = -rng.random() * 48 * 3600 if rng.random() < .02 else -(30 + rng.random() * 1500) * 86400
        fav = rng.choices(names, pref)[0]
        k = 10 if rng.random() < .1 else 1
        while k < 10 and rng.random() < .55:
            k += 1
        add(f"h{i}", dev, ip, ipt, created, lambda: fav if rng.random() < .88 else rng.choices(names, pref)[0],
            sess(), k, lambda: 1.5 + rng.random() * rng.random() * 50, False)

    bursts = [rng.randrange(22) * 3600 for _ in range(4)]
    emu = [hid() for _ in range(max(1, -(-bots // 100)))]
    dcip = [f"203.0.{113 + (x >> 8)}.{x & 255}" for x in range(max(1, -(-bots // 50)))]
    sdev = [hid() for _ in range(max(1, -(-bots // 12)))]
    sip = [f"100.{80 + (x >> 8)}.{x & 255}.{rng.randint(1, 250)}" for x in range(max(1, -(-bots // 5)))]
    for j in range(bots):
        if mode == "naive" or (mode == "mixed" and j % 2 == 0):
            t0 = bursts[j % 4] + rng.random() * 2400
            add(f"b{j}", emu[j % len(emu)], dcip[j % len(dcip)], "datacenter", t0 - rng.random() * 20 * 3600,
                lambda: target, t0, 10, lambda: 2 + rng.random() * .2, True)
        else:
            add(f"b{j}", sdev[j % len(sdev)], sip[j % len(sip)], "mobile", -(5 + rng.random() * 55) * 86400,
                lambda: target, sess(), rng.randint(6, 10), lambda: 3 + rng.random() * 12, True)

    rows.sort(key=lambda r: r[2])
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["account_id", "contestant", "timestamp", "device_id", "ip", "account_created", "ip_type", "is_bot"])
        w.writerows(rows)
    print(f"wrote {len(rows):,} votes from {humans + bots:,} accounts to {path}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("simulate", help="write a synthetic vote log")
    s.add_argument("out")
    s.add_argument("--humans", type=int, default=600)
    s.add_argument("--bots", type=int, default=300)
    s.add_argument("--mode", choices=["naive", "mixed", "smart"], default="mixed")
    s.add_argument("--seed", type=int, default=42)
    d = sub.add_parser("detect", help="score a vote log")
    d.add_argument("csv")
    d.add_argument("--threshold", type=float, default=30)
    d.add_argument("--signals", default=",".join(SIGNALS), help="comma list of signals to use")
    d.add_argument("--out", help="write flagged accounts to this CSV")
    a = ap.parse_args()
    if a.cmd == "simulate":
        simulate(a.out, a.humans, a.bots, mode=a.mode, seed=a.seed)
    else:
        accts, votes = load(a.csv)
        report(accts, votes, score(accts, votes, set(a.signals.split(","))), a.threshold, a.out)


if __name__ == "__main__":
    main()
