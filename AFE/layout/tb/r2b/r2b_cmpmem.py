#!/usr/bin/env python3
"""R2B diagnostic: is the trial-2 threshold shift after a large trial-1 excursion of the DAC plate (the missing code 1024 that every driver candidate keeps, sim/r2b/drv_K*_typ.log)
a property of the comparator cmp_p (design netlist AFE/adc/spice/comparator.spice), of the floating plate / Cref nodes, or of neither?
Comparator ALONE, no DAC, no drivers.  Pairs of trials, period 1 us: trial 1 = plate step h (the history) at 0.1 us, trial 2 = plate step to d at 0.6 us (d swept), comparator clock of the
x2lib timing of the corner (rise T0 - arr after each plate step, width W); between pairs the plate and Cref nodes are reset to vcm (ideal switch 0.90-0.98 us, the sampling phase).
Variants: A = plate t floating (C_T 3.4 pF driven through itself from a PWL node) and Cref node floating (7 pF), B = t floating, inp ideal vcm, C = t ideal source, inp ideal vcm.
Histories h = +0.82 V (code 1024: trial 1 rejects with T 0.82 V above), 0, -0.82 V.  Threshold of trial 2 = the d where the decision flips, in LSB (3.3 V / 4096) relative to h = 0.
usage: r2b_cmpmem.py [typ|ff85|ss-40]  -> AFE/layout/sim/r2b/cmpmem_<ck>.log"""
import os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(H, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'AFE/adc/scripts'))
import x2lib as X
ck = sys.argv[1] if len(sys.argv) > 1 else 'typ'
corner, temp, vdd, dig = X.COR[ck]; tim = X.TIM[dig]; LSB = vdd / 4096; vcm = vdd / 2
D_LSB = np.arange(-16.0, 4.01, 0.25); HIST = (0.82, 0.0, -0.82); PER = 1e-6
dt_ck = tim['T0'] - tim['arr']
pairs = [(h, d) for d in D_LSB for h in HIST]
out = os.path.join(REPO, 'AFE/layout/sim/r2b/cmpmem_%s.log' % ck); L = []
def P(s): print(s, flush=True); L.append(s)


def netlist(var):
    dr = [(0.0, 0.0)]; ck_ = [(0.0, 0.0)]; rs = [(0.0, vdd)]
    for i, (h, d) in enumerate(pairs):
        t0 = i * PER
        for ts, v in ((t0 + 0.1e-6, h), (t0 + 0.6e-6, d * LSB), (t0 + 0.9e-6, 0.0)):
            dr += [(ts, dr[-1][1]), (ts + 0.1e-9, v)]
        for ts in (t0 + 0.1e-6, t0 + 0.6e-6):
            tc = ts + dt_ck; ck_ += [(tc, 0.0), (tc + 0.2e-9, vdd), (tc + tim['W'], vdd), (tc + tim['W'] + 0.2e-9, 0.0)]
        rs += [(t0 + 0.02e-6, vdd), (t0 + 0.0201e-6, 0.0), (t0 + 0.9e-6, 0.0), (t0 + 0.9001e-6, vdd), (t0 + 0.98e-6, vdd), (t0 + 0.9801e-6, 0.0)]
    pw = lambda pts: 'PWL(' + ' '.join('%.12e %.6g' % p for p in pts) + ')'
    Lx = X.header(ck, 'R2B comparator memory variant %s' % var, amp=False)
    Lx += ['Vdd vdd 0 %g' % vdd, 'Vcm vcm 0 %g' % vcm, 'Vdr dr 0 ' + pw(dr), 'Vck ck 0 ' + pw(ck_), 'Vrs rs 0 ' + pw(rs), '.model swm sw vt=1.65 vh=0.1 ron=100 roff=1e13']
    if var == 'C': Lx += ['Bt t 0 V=v(vcm)+v(dr)']
    else: Lx += ['Ct t dt 3.4p', 'Edt dt 0 dr 0 1', 'St t vcm rs 0 swm']                # floating plate: C_T to a node that carries the DAC step, reset to vcm between pairs
    if var == 'A': Lx += ['Cci ci 0 7p', 'Sci ci vcm rs 0 swm']
    else: Lx += ['Vci ci vcm 0']
    Lx += ['Xc ci t ck q qn vdd 0 cmp_p', 'Cq q 0 5f', 'Cqn qn 0 5f']
    Lx += ['.save v(q) v(t) v(ci)', '.tran 50p %.6e 0 1n' % (len(pairs) * PER), '.control', 'run', 'write @RAW@ v(q) v(t) v(ci)', '.endc', '.end']
    return '\n'.join(Lx) + '\n'


P('# R2B comparator-memory test %s (%s %s C, VDD %g): cmp_p alone, plate step -> clock %.2f ns, clock width %.2f ns, pairs of trials 1 us apart, d grid %g .. %g LSB step 0.25' % (ck, corner, temp, vdd, dt_ck * 1e9, tim['W'] * 1e9, D_LSB[0], D_LSB[-1]))
res = X.run_jobs([('cmpmem_%s_%s' % (ck, v), netlist(v)) for v in 'ABC'], npar=2, wall=5400, tag='cmpmem', log=P)
for v in 'ABC':
    r = res['cmpmem_%s_%s' % (ck, v)]
    if not r['ok']: P('variant %s FAILED: %s' % (v, r['tail'])); continue
    w = X.Wave(r['raw']); q = w.a[:, w.names.index('v(q)')]; tv = w.a[:, w.names.index('v(t)')]; cv = w.a[:, w.names.index('v(ci)')]
    thr = {}
    for h in HIST:
        dec = []
        for i, (hh, d) in enumerate(pairs):
            if hh != h: continue
            te = i * PER + 0.6e-6 + dt_ck + tim['W'] - 0.3e-9; k = np.searchsorted(w.t, te)
            dec.append((d, q[k] > vdd / 2))
        ds = np.array([x[0] for x in dec]); keep = np.array([x[1] for x in dec])          # keep (q = 1) <=> ci > t <=> d below the threshold
        flips = [0.5 * (ds[j] + ds[j + 1]) for j in range(len(ds) - 1) if keep[j] != keep[j + 1]]
        thr[h] = flips
        P('variant %s history %+.2f V: trial-2 decision flips at d = %s LSB' % (v, h, ', '.join('%+.3f' % f for f in flips) or 'none (all %s)' % keep[0]))
    if all(len(thr[h]) == 1 for h in HIST):
        P('  VARIANT %s: threshold shift vs history 0: h=+0.82 V %+.2f LSB, h=-0.82 V %+.2f LSB' % (v, thr[0.82][0] - thr[0.0][0], thr[-0.82][0] - thr[0.0][0]))
open(out, 'w').write('\n'.join(L) + '\n')
