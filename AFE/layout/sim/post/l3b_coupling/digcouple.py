import sys, json
sys.argv = ['x']
exec(open('/tmp/l3b_scratch/ana/pairs.py').read().split('top = pairmap')[0])
F = pairmap('/tmp/l3b_scratch/flow/dbs_afe_top.pex.spice')
H = pairmap('/tmp/l3b_scratch/hext/top_hier_flat.spice')
DIGP = ('SCLK', 'CS', 'DIN', 'DOUT', 'RSTN')
def isdig(n): return n.startswith(DIGP) or n.startswith('afe_dig') or n.startswith('u_dig')
res = {}
for net, P, names in (('flat', F, ['REC[%d]' % i for i in range(4)] + ['E[%d]' % i for i in range(4)] + ['IPG[%d]' % i for i in range(4)] + ['REF']),
                      ('hier', H, ['afe_ch_3/vcmo', 'afe_ch_3/vg2', 'afe_ch_3/vrs', 'afe_ch_3/vg1', 'afe_ch_3/vbn', 'afe_ch_3/vcm'] + ['afe_ch_%d/amp_ch_0/out' % i for i in range(4)] + ['REC[%d]' % i for i in range(4)])):
    for t in names:
        tot = 0.0; per = {}
        for k, v in P.items():
            if t in k:
                o = [x for x in k if x != t][0]
                if isdig(o):
                    tot += v; per[o] = per.get(o, 0) + v
        res['%s:%s' % (net, t)] = dict(to_digital_fF=round(tot, 3), top=sorted(((k, round(v, 3)) for k, v in per.items()), key=lambda kv: -kv[1])[:4])
        print('%-28s to digital %7.3f fF  %s' % (net + ':' + t, tot, res['%s:%s' % (net, t)]['top']))
json.dump(res, open('/tmp/l3b_scratch/ana/dig_coupling.json', 'w'), indent=1)
# which names does the hier netlist use for the macro?
import collections
c = collections.Counter(n.split('/')[0] for k in H for n in k if '/' in n)
print(c.most_common(12))
