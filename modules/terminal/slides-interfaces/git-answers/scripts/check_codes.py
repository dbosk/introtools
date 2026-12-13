"""Check a coder's output file against its sheet (format and quotes only)."""
import json, re, sys, collections
out, sheet, items = sys.argv[1], sys.argv[2], sys.argv[3]
ids = re.findall(r'^===== ITEM (S\d+) =====$', open(sheet).read(), re.M)
ans = {r['item']: r for r in json.load(open(items))}
def norm(s):
    s = re.sub(r' <https?://[^>]*>', '', s)
    s = re.sub(r'\[key:([^\]]*)\]', r'\1', s)
    s = s.replace('\\\n', ' ').replace('`', '')
    s = s.translate(str.maketrans({'\u2019': "'", '\u2018': "'", '\u201c': '"', '\u201d': '"'}))
    return re.sub(r'\s+', ' ', s).strip().lower()
rows, errs, reasons = [], [], collections.Counter()
for n, l in enumerate(open(out), 1):
    if not l.strip() or l.startswith('#'): continue
    c = l.rstrip('\n').split('\t')
    if len(c) != 10: errs.append(f'line {n}: {len(c)} columns'); continue
    it, C, G, X, L, F, K, CAT, R, conf = c
    rows.append(it)
    if not all(v in '01' and v for v in (C, G, X, L, F)): errs.append(f'{it}: flag not 0/1')
    if C == '1' and X != '1': errs.append(f'{it}: C=1 but X=0')
    want = {('1','0'):'command-only',('0','1'):'gui-only',('1','1'):'both',('0','0'):'neither'}.get((C,G))
    if CAT != want: errs.append(f'{it}: CAT {CAT} != {want}')
    if (C == '1') != (K in ('git','shell','both')) or (C == '0' and K != '-'): errs.append(f'{it}: K {K} with C={C}')
    try:
        if not 0 <= float(conf) <= 1: raise ValueError
    except ValueError: errs.append(f'{it}: confidence {conf}')
    a = norm(ans[it]['answer']) if it in ans else ''
    for q in re.findall(r'"((?:[^"\\]|\\.){3,}?)"', R):
        q = q.replace('\\"', '"')
        for frag in re.split(r'\.\.\.|…', q):
            if len(frag.strip()) >= 3 and norm(frag) not in a:
                errs.append(f'{it}: quote not in answer: "{frag[:60]}"')
    reasons[norm(R)] += 1
if rows != ids: errs.append(f'rows {len(rows)} vs sheet {len(ids)}; missing {sorted(set(ids)-set(rows))[:10]}; extra {sorted(set(rows)-set(ids))[:5]}; order ok={[r for r in rows if r in ids]==[i for i in ids if i in rows]}')
for r, k in reasons.items():
    if k >= 3: errs.append(f'reason shared by {k} rows: {r[:60]}')
print('\n'.join(errs) if errs else 'OK', f'({len(rows)} rows)')
