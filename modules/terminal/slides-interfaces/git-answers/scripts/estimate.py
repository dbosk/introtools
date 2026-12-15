"""Final codes and estimates for the SO part of the git measurement."""
import json, math, random, sys, collections
S = sys.argv[1]
def load(f): return {l.split('\t')[0]: l.rstrip('\n').split('\t') for l in open(f) if l.strip()}
A, B, T = load(f'{S}/A-all.tsv'), load(f'{S}/B-all.tsv'), load(f'{S}/T-adjudicated.tsv')
H = 'C G X L F K CAT'.split()
final = {}
for i in A:
    src = T[i] if i in T else A[i]
    final[i] = dict(zip(H, src[1:8]), source='third' if i in T else 'agreed')
key = {k['item']: k for k in json.load(open(f'{S}/key.json'))}
strata = json.load(open(f'{S}/samples.json'))['day_sample']['strata']
def wilson(x, n, z=1.959964):
    if n == 0: return (float('nan'),) * 2
    p = x / n; d = 1 + z*z/n; c = p + z*z/(2*n); h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))
    return ((c-h)/d, (c+h)/d)
def pct(v): return f'{100*v:.1f}'
day = [i for i in final if key[i]['group'] == 'day']
res = {'n_items': len(final), 'third_coded': len(T)}
N = sum(s['population_total'] for s in strata.values())
def strat_est(items_by_h, flag):
    return sum(strata[h]['population_total'] / N * (sum(final[i][flag] == '1' for i in it) / len(it))
               for h, it in items_by_h.items())
by_h = collections.defaultdict(list); days_h = collections.defaultdict(lambda: collections.defaultdict(list))
# Every drawn day is a cluster, also a day without a git question that
# has an accepted answer (14 of the 28 days of 2023-): the bootstrap
# resamples the days that were drawn, not only the days that held items.
for d in json.load(open(f'{S}/samples.json'))['day_sample']['days_drawn']:
    days_h[d['stratum']][d['day']]
for i in day:
    h = key[i]['stratum']; by_h[h].append(i); days_h[h][key[i]['day']].append(i)
out = []
for flag in ('C', 'G', 'X', 'L'):
    est = strat_est(by_h, flag)
    rng = random.Random(20261217); reps = []
    for _ in range(10000):
        bh = {}
        for h, dd in days_h.items():
            ds = list(dd.values()); pick = [rng.choice(ds) for _ in ds]
            bh[h] = [i for d in pick for i in d]
        reps.append(strat_est({h: v for h, v in bh.items() if v}, flag))
    reps.sort(); lo, hi = reps[249], reps[9749]
    x = sum(final[i][flag] == '1' for i in day); w = wilson(x, len(day))
    out.append(f'DAY {flag}: stratified {pct(est)} % (cluster bootstrap 95 % {pct(lo)}-{pct(hi)}); unweighted {x}/{len(day)} = {pct(x/len(day))} % (Wilson {pct(w[0])}-{pct(w[1])})')
    for h in ('<=2012', '2013-17', '2018-22', '2023-'):
        it = by_h[h]; xh = sum(final[i][flag] == '1' for i in it)
        ds = list(days_h[h].values()); r2 = random.Random(20261217); rr = []
        for _ in range(10000):
            pick = [r2.choice(ds) for _ in ds]; its = [i for d in pick for i in d]
            if its: rr.append(sum(final[i][flag] == '1' for i in its) / len(its))
        rr.sort(); wl = wilson(xh, len(it))
        out.append(f'   {h}: {xh}/{len(it)} = {pct(xh/len(it))} % (days {len(ds)}, bootstrap {pct(rr[int(.025*len(rr))])}-{pct(rr[int(.975*len(rr))-1])}, Wilson {pct(wl[0])}-{pct(wl[1])}); N_h {strata[h]["population_total"]}')
cat = collections.Counter(final[i]['CAT'] for i in day)
out.append('DAY CAT unweighted: ' + str(dict(cat)))
for h in ('<=2012', '2013-17', '2018-22', '2023-'):
    out.append(f'   {h} CAT: ' + str(dict(collections.Counter(final[i]['CAT'] for i in by_h[h]))))
out.append('DAY years: ' + str(sorted(collections.Counter(key[i]['day'][:4] for i in day).items())))
out.append('DAY K (C=1): ' + str(dict(collections.Counter(final[i]['K'] for i in day if final[i]['C'] == '1'))))
gui = [i for i in final if key[i]['group'] != 'day']
for flag in ('C', 'G', 'X'):
    x = sum(final[i][flag] == '1' for i in gui); w = wilson(x, len(gui))
    out.append(f'GUI {flag}: {x}/{len(gui)} = {pct(x/len(gui))} % (Wilson {pct(w[0])}-{pct(w[1])})')
out.append('GUI CAT: ' + str(dict(collections.Counter(final[i]['CAT'] for i in gui))))
for g in sorted({key[i]['group'] for i in gui}):
    it = [i for i in gui if key[i]['group'] == g]
    out.append(f'   {g}: n={len(it)} C={sum(final[i]["C"]=="1" for i in it)} G={sum(final[i]["G"]=="1" for i in it)} ' + str(dict(collections.Counter(final[i]['CAT'] for i in it))))
out.append('GUI years: ' + str(sorted(collections.Counter(str(1970 + key[i]['creation_date'] // 31556952) for i in gui).items())))
print('\n'.join(out))
json.dump({'final': final}, open(f'{S}/final-codes.json', 'w'), indent=1)
