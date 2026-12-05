#!/usr/bin/env python3
"""R2A additions (user request of 2026-12-05), ADC alone, same closed-loop staircase method as r2a_lin.py (16 conversions per transient, frame 0 discarded):
  ff85fix          re-run the conversions of $AFE_SCRATCH/r2a/lin_ff85.npz that failed (code -1) and write them back (the original is kept as lin_ff85_orig.npz)
  win <tag> <ck> <B,B,...>   windows around the transition into each B: stage a = 12 inputs at 1 LSB pitch around (B + OFF) LSB, stage b = 24 inputs at 0.25 LSB over [t - 3.5, t + 2.5) LSB
                   around the stage-a transition t.  The ADC netlist is r2alib's: the extracted adc_ch, or the SCHEMATIC design cells with R2A_ADC=schematic.  -> $AFE_SCRATCH/r2a/win_<tag>.npz
  fine <tag> <ck> <B,B,...>  FINE windows on the extracted adc_ch: 1/16 LSB pitch from the window transition into B-3 minus 0.25 LSB to the transition into B plus 0.25 LSB (from lin_<ck>.npz):
                   tests whether the codes the 0.25 LSB windows report as missing exist at all.  -> $AFE_SCRATCH/r2a/win_<tag>.npz
  eval <tag> [<tag2>]        transitions, DNL, missing codes, local step and T jump per boundary (definitions of r2a_lin_report.py) -> sim/r2a/win_<tag>.log;
                   with 'pex_typ' as a tag: the same boundaries taken from lin_typ.npz (the dense windows of r2a_lin.py)"""
import os, sys, time, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
mode = sys.argv[1]
if mode == 'eval':
    OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sim', 'r2a')); BIG = os.path.join(os.environ.get('AFE_SCRATCH', '/tmp/rev2_scratch'), 'r2a')
else:
    import r2a_lin as RL
    R, X, A = RL.R, RL.X, RL.A; OUT, BIG = R.OUT, R.BIG
OFFS = {'typ': 30.3, 'ff85': 40.5, 'ss-40': 22.1}           # schematic code offset (x2_inl_step.py OFF), only to place the stage-a inputs


def cal_from(X, ck, z):
    cal = X.Cal(X.COR[ck][2]); cal.theta, cal.alpha, cal.c0 = float(z['theta']), float(z['alpha']), float(z['c0']); cal.gw = z['gw']; cal.obs = [tuple(r) for r in z['obs']]
    return cal


def analyse(v, c, t, B, lsb):
    """dense set around B -> dict(trans, dnl, missing, step, tjump)"""
    o = np.argsort(v); v, c, t = v[o], c[o], t[o]; tw = {}; miss = []
    for i in range(len(v) - 1):
        if c[i + 1] > c[i]:
            for kk in range(int(c[i]) + 1, int(c[i + 1]) + 1): tw[kk] = 0.5 * (v[i] + v[i + 1])
            if c[i + 1] - c[i] >= 2: miss += list(range(int(c[i]) + 1, int(c[i + 1])))
    dnl = {}
    for kk in tw:
        if kk + 1 in tw: dnl[kk] = (tw[kk + 1] - tw[kk]) / lsb - 1 if tw[kk + 1] > tw[kk] else -1.0
    r = dict(trans=tw, dnl=dnl, missing=miss, step=None, tjump=None, pitch=float(np.median(np.diff(v))) / lsb, nonmono=int(np.sum(np.diff(c) < 0)))
    if B in tw:
        lo = [x / lsb - kk for kk, x in tw.items() if kk < B and x < tw[B] - 1e-3 * lsb]; hi = [x / lsb - kk for kk, x in tw.items() if kk > B and x > tw[B] + 1e-3 * lsb]
        if lo and hi: r['step'] = float(np.mean(lo) - np.mean(hi))
        ib = np.where(c >= B)[0]
        if len(ib) and ib[0] > 0: r['tjump'] = float(t[ib[0] - 1] - t[ib[0]])
    return r


if mode == 'ff85fix':
    ck = 'ff85'; f = os.path.join(BIG, 'lin_ff85.npz'); z = dict(np.load(f)); bk = os.path.join(BIG, 'lin_ff85_orig.npz')
    if not os.path.exists(bk): np.savez(bk, **z)
    d2 = z['d2']; bad = np.where(d2[:, 1] < 0)[0]; cal = cal_from(X, ck, z); t0 = time.time()
    logf = os.path.join(OUT, 'lin_ff85.log')
    def P(s): print(s, flush=True); open(logf, 'a').write(s + '\n')
    P('# R2A ff85fix %s: re-run of the %d failed stage-2 conversions (windows %s), same method' % (time.strftime('%Y-%m-%d %H:%M'), len(bad), sorted(set(z['b2'][bad].astype(int)))))
    r = RL.run_set(ck, list(d2[bad, 0]), 'r2fix_ff85', cal, P)
    d2[bad] = r; z['d2'] = d2; z['theta'], z['alpha'], z['c0'], z['gw'], z['obs'] = cal.theta, cal.alpha, cal.c0, cal.gw, np.array(cal.obs, float)
    np.savez(f, **z); P('ff85fix done: %d conversions, %d failed, wall %.0f s' % (len(r), int((r[:, 1] < 0).sum()), time.time() - t0))
elif mode in ('win', 'fine'):
    tag, ck, Bs = sys.argv[2], sys.argv[3], [int(x) for x in sys.argv[4].split(',')]
    vdd = X.COR[ck][2]; lsb = vdd / 4096; t0 = time.time(); logf = os.path.join(OUT, 'win_%s.log' % tag); open(logf, 'w').close()
    def P(s): print(s, flush=True); open(logf, 'a').write(s + '\n')
    adc = os.environ.get('R2A_ADC', 'extracted adc_ch ' + os.path.relpath(R.PEX_ADC, R.lptb.REPO))
    P('# R2A %s %s %s %s: ADC alone (%s), ideal staircase, closed-loop replay; boundaries %s' % (mode, tag, ck, time.strftime('%Y-%m-%d %H:%M'), adc, Bs))
    cal = X.Cal(vdd)
    if os.environ.get('R2A_ADC') != 'schematic': P('predictor ' + R.seed_cal(X, ck, cal))
    else: cal.theta = -OFFS[ck] * lsb
    D, Bl = [], []
    if mode == 'win':
        va = [(B, (B + OFFS[ck] + q + 0.5 + 0.13 * np.sin(1.7 * q)) * lsb) for B in Bs for q in np.arange(-6, 6)]
        if os.environ.get('R2A_ADC') != 'schematic':
            pr = RL.predict_transitions(ck, np.load(os.path.join(BIG, 'lin_%s.npz' % ck))['d1']); va = [(B, pr[B] + (q + 0.5) * lsb) for B in Bs for q in np.arange(-6, 6)]
        ra = RL.run_set(ck, [x[1] for x in va], 'r2w_%s_a' % tag, cal, P); D.append(ra); Bl += [x[0] for x in va]
        P('stage a done: %d conversions, %d failed, wall %.0f s' % (len(ra), int((ra[:, 1] < 0).sum()), time.time() - t0))
        vb = []
        for B in Bs:
            m = (np.array(Bl) == B) & (ra[:, 1] >= 0); v, c = ra[m, 0], ra[m, 1]
            lo = v[c < B]; hi = v[c >= B]
            if len(lo) == 0 or len(hi) == 0: P('boundary %d: stage a does not straddle (codes %d..%d), window centred on the guess' % (B, c.min(), c.max())); tb = (B + OFFS[ck]) * lsb
            else: tb = 0.5 * (lo.max() + hi[hi > lo.max()].min()) if (hi > lo.max()).any() else hi.min()
            vb += [(B, tb + (q + 0.125) * lsb) for q in np.arange(-3.5, 2.5, 0.25)]
        rb = RL.run_set(ck, [x[1] for x in vb], 'r2w_%s_b' % tag, cal, P); D.append(rb); Bl += [x[0] for x in vb]
    else:
        z = np.load(os.path.join(BIG, 'lin_%s.npz' % ck)); d2, b2 = z['d2'], z['b2']; vf = []
        cal = cal_from(X, ck, z)
        for B in Bs:
            m = (b2 == B) & (d2[:, 1] >= 0); tw = analyse(d2[m, 0], d2[m, 1], d2[m, 2], B, lsb)['trans']
            a = tw.get(B - 3, min(tw.values())) - 0.25 * lsb; b = tw[B] + 0.25 * lsb
            vf += [(B, x) for x in np.arange(a, b, lsb / 16) + lsb / 32]
        P('fine windows: %d inputs at 1/16 LSB' % len(vf))
        rf = RL.run_set(ck, [x[1] for x in vf], 'r2f_%s' % tag, cal, P); D.append(rf); Bl += [x[0] for x in vf]
    D = np.concatenate(D); np.savez(os.path.join(BIG, 'win_%s.npz' % tag), d=D, b=np.array(Bl), ck=ck, theta=cal.theta, alpha=cal.alpha, c0=cal.c0, gw=cal.gw, obs=np.array(cal.obs, float))
    P('%s %s done: %d conversions, %d failed, wall %.0f s | predictor %s' % (mode, tag, len(D), int((D[:, 1] < 0).sum()), time.time() - t0, cal.fitinfo))
elif mode == 'eval':
    tags = sys.argv[2:]; res = {}; lsb = 3.3 / 4096; L = []
    def P(s): print(s); L.append(s)
    for tag in tags:
        if tag == 'pex_typ':
            z = np.load(os.path.join(BIG, 'lin_typ.npz')); d, b = z['d2'], z['b2']
        else:
            z = np.load(os.path.join(BIG, 'win_%s.npz' % tag)); d, b = z['d'], z['b']
        res[tag] = {}
        for B in sorted(set(b.astype(int))):
            m = (b == B) & (d[:, 1] >= 0)
            res[tag][B] = analyse(d[m, 0], d[m, 1], d[m, 2], B, lsb)
    Bs = sorted(set.intersection(*[set(r) for r in res.values()]))
    P('# R2A window comparison %s (sources $AFE_SCRATCH/r2a/win_<tag>.npz, lin_typ.npz; definitions of r2a_lin_report.py; local step +-0.18 LSB at 0.25 LSB pitch)' % ' vs '.join(tags))
    for B in Bs:
        for tag in tags:
            r = res[tag][B]; near = {k: v for k, v in r['dnl'].items() if B - 4 <= k <= B + 2}
            P('B %4d %-12s pitch %.3f LSB | local step %s | T jump %s | missing %s | DNL %s | non-monotonic %d' % (B, tag, r['pitch'], '%+.2f' % r['step'] if r['step'] is not None else '-', '%+.2f' % r['tjump'] if r['tjump'] is not None else '-',
              [k for k in r['missing'] if B - 4 <= k <= B + 2] or 'none', ' '.join('%d:%+.2f' % kv for kv in sorted(near.items())), r['nonmono']))
    json.dump({t: {str(B): dict(step=r['step'], tjump=r['tjump'], missing=r['missing'], dnl={str(k): v for k, v in r['dnl'].items()}) for B, r in rr.items()} for t, rr in res.items()},
              open(os.path.join(OUT, 'win_%s.json' % '_vs_'.join(tags)), 'w'), indent=1)
    open(os.path.join(OUT, 'win_%s.log' % '_vs_'.join(tags)), 'w').write('\n'.join(L) + '\n')
