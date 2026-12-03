import json, subprocess, sys, itertools
R = '/foss/designs/ENGN2912E_Project/'
def cp(net, names):
    o = subprocess.run([sys.executable, '/tmp/l3b_scratch/ana/coupling.py', net, ','.join(names)], capture_output=True, text=True).stdout
    return json.loads(o)
# full map of pair couplings
import re, collections
def pairmap(net):
    def val(s):
        m = re.match(r'([\d.eE+-]+)([a-zA-Z]*)', s); v = float(m.group(1)); u = m.group(2).lower()
        return v * {'f': 1e-15, 'p': 1e-12, 'n': 1e-9, 'u': 1e-6, '': 1}.get(u[:1], 1)
    P = collections.Counter(); cur = ''; L = []
    for ln in open(net, errors='replace'):
        ln = ln.rstrip('\n')
        if ln.startswith('+'): cur += ' ' + ln[1:]
        else: L.append(cur); cur = ln
    L.append(cur)
    for ln in L:
        p = ln.split()
        if len(p) >= 4 and p[0][:1] in 'cC' and p[1] != p[2]:
            P[frozenset((p[1], p[2]))] += val(p[3]) * 1e15
    return P
top = pairmap('/tmp/l3b_scratch/hext/top_hier_flat.spice')
amp = pairmap(R + 'AFE/layout/sim/flow/amp_ch.pex.spice')
bia = pairmap(R + 'AFE/layout/sim/flow/bias_genc.pex.spice')
# top name -> amp_ch port, bias_genc port
M = {'vbn': ('vbn', 'vbn'), 'vcm': ('vcm', 'vcm_in'), 'vg1': ('vg1', 'vg1'), 'vcmo': ('vcmo', 'vcm_out'), 'vg2': ('vg2', 'vg2'), 'vrs': ('vrs', 'vrs'), 'REF': ('ref', None), 'VDD': ('vdd', 'vdd'), 'VSS': ('vss', 'vss')}
tn = lambda k: k if k in ('REF', 'VDD', 'VSS') else 'afe_ch_3/' + k
res = {}
for a in ('vcmo', 'vg2', 'vrs'):
    rows = []
    for b in M:
        if b == a: continue
        t = top.get(frozenset((tn(a), tn(b))), 0.0)
        am = amp.get(frozenset((M[a][0], M[b][0])), 0.0)
        bi = bia.get(frozenset((M[a][1], M[b][1])), 0.0) if M[b][1] and M[a][1] else 0.0
        rows.append(dict(neighbour=b, top_total_fF=round(t, 2), in_4_amp_ch_fF=round(4 * am, 2), in_bias_genc_fF=round(bi, 2), top_wiring_fF=round(t - 4 * am - bi, 2)))
    # everything else (other signal nets): total minus listed
    tot = sum(v for k, v in top.items() if tn(a) in k)
    listed = sum(r['top_total_fF'] for r in rows)
    res[a] = dict(total_fF=round(tot, 2), rows=rows, other_nets_fF=round(tot - listed, 2))
json.dump(res, open('/tmp/l3b_scratch/ana/bias_coupling.json', 'w'), indent=1)
for a, d in res.items():
    print('%s total %.1f fF, other nets %.1f fF' % (a, d['total_fF'], d['other_nets_fF']))
    for r in d['rows']:
        print('   %-5s top %7.2f  4xamp %6.2f  bias %5.2f  -> top wiring %7.2f' % (r['neighbour'], r['top_total_fF'], r['in_4_amp_ch_fF'], r['in_bias_genc_fF'], r['top_wiring_fF']))
