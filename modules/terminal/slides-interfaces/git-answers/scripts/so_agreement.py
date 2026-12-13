"""Agreement between coders A and B on the Stack Overflow items.

Usage: python3 so_agreement.py SO_DIR (holds A-all.tsv and B-all.tsv).
Percentage agreement and Cohen's kappa per attribute, and the number of
items with any disagreement (those went to the third coder).
"""
import sys

D = sys.argv[1]


def load(f):
    return {l.split("\t")[0]: l.rstrip("\n").split("\t")
            for l in open(f"{D}/{f}") if l.strip()}


A, B = load("A-all.tsv"), load("B-all.tsv")
ids = sorted(A)
for j, h in enumerate("C G X L F K CAT".split(), 1):
    a, b = [A[i][j] for i in ids], [B[i][j] for i in ids]
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum(a.count(c) / n * b.count(c) / n for c in set(a) | set(b))
    print(f"{h}: agreement {100 * po:.1f} %, kappa {(po - pe) / (1 - pe):.3f}")
print("any disagreement:",
      sum(any(A[i][j] != B[i][j] for j in range(1, 7)) for i in ids))
