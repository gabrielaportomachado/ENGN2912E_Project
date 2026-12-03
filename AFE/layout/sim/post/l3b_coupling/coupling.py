import sys, re, collections, json
net = sys.argv[1]
targets = sys.argv[2].split(',')
def val(s):
    m = re.match(r'([\d.eE+-]+)([a-zA-Z]*)', s); v = float(m.group(1)); u = m.group(2).lower()
    return v * {'f': 1e-15, 'p': 1e-12, 'n': 1e-9, 'u': 1e-6, '': 1}.get(u[:1], 1)
lines, cur = [], ''
for ln in open(net, errors='replace'):
    ln = ln.rstrip('\n')
    if ln.startswith('+'): cur += ' ' + ln[1:]
    else: lines.append(cur); cur = ln
lines.append(cur)
G = {'VSS', 'vss', '0', 'GND', 'gnd'}
out = {}
for t in targets:
    by = collections.Counter()
    for ln in lines:
        p = ln.split()
        if len(p) < 4 or p[0][0] not in 'cC': continue
        a, b = p[1], p[2]
        if t not in (a, b) or a == b: continue
        o = b if a == t else a
        by[o] += val(p[3])
    tot = sum(by.values()); gnd = sum(v for k, v in by.items() if k in G)
    sig = sorted(((k, v) for k, v in by.items() if k not in G), key=lambda kv: -kv[1])
    out[t] = dict(total_fF=round(tot * 1e15, 3), to_vss_fF=round(gnd * 1e15, 3), to_signals_fF=round((tot - gnd) * 1e15, 3),
                  top=[(k, round(v * 1e15, 3)) for k, v in sig[:8]])
print(json.dumps(out, indent=1))
