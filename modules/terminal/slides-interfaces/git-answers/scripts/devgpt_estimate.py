"""Agreement and shares for the DevGPT part of the git measurement.

Usage: python3 devgpt_estimate.py DEVGPT_DIR

DEVGPT_DIR holds key.json, the step-0 codes (A0-all.tsv, B0-all.tsv,
T0.tsv) and the attribute codes (DA-all.tsv, DB-all.tsv,
DT-adjudicated.tsv). The final value of an item is the third coder's
where there is one, else coder A's (which equals B's).
"""
import collections
import json
import math
import sys

D = sys.argv[1]


def load(f):
    return {l.split("\t")[0]: l.rstrip("\n").split("\t")
            for l in open(f"{D}/{f}") if l.strip()}


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum(a.count(c) / n * b.count(c) / n for c in set(a) | set(b))
    return po, (po - pe) / (1 - pe) if pe < 1 else float("nan")


def wilson(x, n, z=1.959964):
    p = x / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return f"{100 * (c - h) / d:.1f}-{100 * (c + h) / d:.1f}"


key = {k["item"]: k for k in json.load(open(f"{D}/key.json"))}
A0, B0, T0 = load("A0-all.tsv"), load("B0-all.tsv"), load("T0.tsv")
ids = sorted(A0)
a, b = [A0[i][1] for i in ids], [B0[i][1] for i in ids]
po, k = kappa(a, b)
print(f"step 0: n {len(ids)}, agreement {100 * po:.1f} %, kappa {k:.3f}, "
      f"to third {sum(x != y for x, y in zip(a, b))}")
ay, by = [x == "yes" for x in a], [x == "yes" for x in b]
po, k = kappa(ay, by)
print(f"step 0, yes vs not: agreement {100 * po:.1f} %, kappa {k:.3f}")
s0 = {i: (T0[i][1] if i in T0 else A0[i][1]) for i in ids}
print("step 0 final:", dict(collections.Counter(s0.values())))
for v in ("yes", "msg", "no"):
    print(f"  {v} by first source:", dict(collections.Counter(
        key[i]["sources"][0] for i in ids if s0[i] == v)))

H = "C G X L F K CAT".split()
DA, DB, DT = load("DA-all.tsv"), load("DB-all.tsv"), load("DT-adjudicated.tsv")
cid = sorted(DA)
for j, h in enumerate(H, 1):
    po, k = kappa([DA[i][j] for i in cid], [DB[i][j] for i in cid])
    print(f"{h}: agreement {100 * po:.1f} %, kappa {k:.3f}")
print("to third:", len(DT))
final = {i: dict(zip(H, (DT[i] if i in DT else DA[i])[1:8])) for i in cid}
for label, sel in (("yes", ("yes",)), ("yes+msg", ("yes", "msg"))):
    it = [i for i in cid if s0[i] in sel]
    n = len(it)
    print(f"== {label}, n = {n}")
    for f in ("C", "G", "X", "L", "F"):
        x = sum(final[i][f] == "1" for i in it)
        print(f"  {f}: {x}/{n} = {100 * x / n:.1f} % (Wilson {wilson(x, n)})")
    print("  CAT", dict(collections.Counter(final[i]["CAT"] for i in it)))
    print("  C by first source:", {s: (sum(final[i]["C"] == "1" for i in it
                                           if key[i]["sources"][0] == s),
                                       sum(key[i]["sources"][0] == s for i in it))
                                   for s in ("file", "commit", "issue", "pr",
                                             "discussion")})
