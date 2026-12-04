#!/usr/bin/env python3
"""R2A item 2 (Monte Carlo, ESTIMATE): DNL / INL of the 12-bit split 6+6 DAC with unit-capacitor mismatch, the D2 model (AFE/adc/scripts/d2lib.Dac, d2_dnl.py: every unit and the bridge an independent
Gaussian, sigma_u = A_C / sqrt(unit area), A_C = 0.5 %*um), at typ, n chips (default 200, seeds 1000 + s as d2_dnl.py).  Unit side as drawn in adc_ch: 5.085 x 5.0 um (MIM anchor of lptb.py).
(a) MISMATCH ALONE (ideal network, no parasitics: the D2 numbers).
(b) MISMATCH + AS-BUILT: the DNL that the extracted adc_ch shows with nominal devices at typ (r2a_lin.py dense windows, codes B-2 .. B+1 around every 64-multiple) added code by code to (a);
    codes outside the windows get the mismatch DNL only (their as-built DNL is not measured).
Missing code = DNL <= -1 (code width zero).  INL = endpoint line (d2lib.dnl_inl) for (a); for (b) the as-built INL is reported separately (r2a_lin.py), not added.
usage: r2a_mc.py [n=200]   -> sim/r2a/mc.log"""
import os, sys, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.normpath(os.path.join(H, '..', '..', '..', 'adc', 'scripts')))
from d2lib import Dac, dnl_inl
OUT = os.path.normpath(os.path.join(H, '..', '..', 'sim', 'r2a'))
n = int(sys.argv[1]) if len(sys.argv) > 1 else 200; AC = 0.5; SIDE = (5.085 * 5.0) ** 0.5; sig = AC / 100 / SIDE
L = []
def P(s): print(s); L.append(s)
meas = {}
f = os.path.join(OUT, 'lin_typ.json')
if os.path.exists(f):
    meas = {int(k): v for k, v in json.load(open(f))['dnl'].items()}
P('# R2A Monte Carlo (ESTIMATE, algebra on the D2 capacitor network d2lib.Dac): A_C %.2f %%*um, unit %.3f x %.3f um -> sigma_u %.4f %%, bridge sigma the same; %d chips, typ, seeds 1000+s' % (AC, 5.085, 5.0, sig * 100, n))
P('as-built nominal DNL (extracted adc_ch, typ, r2a_lin.py windows) available for %d codes; |DNL| max among them %.2f LSB' % (len(meas), max([abs(v) for v in meas.values()] or [0])))
ra, rb = [], []
for s in range(1, n + 1):
    d = Dac(rng=np.random.default_rng(1000 + s), sig=sig); dn, inl, st = dnl_inl(d.levels())
    ra.append((np.abs(dn).max(), np.abs(inl).max(), dn.min(), int(np.argmax(np.abs(dn)))))
    db = dn.copy()
    for c, v in meas.items():
        if 0 <= c < len(db): db[c] += v
    rb.append((np.abs(db).max(), db.min(), int(np.argmax(np.abs(db)))))
ra, rb = np.array(ra), np.array(rb)
def pct(x): return '%.1f %%' % (100 * np.mean(x))
P('(a) mismatch alone: DNLmax mean %.3f sigma %.3f max %.3f LSB | INLmax mean %.3f sigma %.3f max %.3f LSB | chips with |DNL| > 1 LSB: %s | with a missing code (DNL <= -1): %s | |INL| > 1: %s | worst carry B (DNL of code B-1) most often %s' %
  (ra[:, 0].mean(), ra[:, 0].std(), ra[:, 0].max(), ra[:, 1].mean(), ra[:, 1].std(), ra[:, 1].max(), pct(ra[:, 0] > 1), pct(ra[:, 2] <= -1), pct(ra[:, 1] > 1),
   ', '.join('%d:%d' % (c + 1, k) for c, k in sorted(zip(*np.unique(ra[:, 3].astype(int), return_counts=True)), key=lambda q: -q[1])[:4])))
if meas:
    P('(b) mismatch + as-built nominal DNL (typ): DNLmax mean %.3f sigma %.3f max %.3f LSB | chips with |DNL| > 1 LSB: %s | with a missing code (DNL <= -1): %s | worst carry B (DNL of code B-1) most often %s' %
      (rb[:, 0].mean(), rb[:, 0].std(), rb[:, 0].max(), pct(rb[:, 0] > 1), pct(rb[:, 1] <= -1), ', '.join('%d:%d' % (c + 1, k) for c, k in sorted(zip(*np.unique(rb[:, 2].astype(int), return_counts=True)), key=lambda q: -q[1])[:4])))
else:
    P('(b) not run: sim/r2a/lin_typ.json (as-built DNL) missing')
json.dump(dict(n=n, A_C=AC, sigma_u=sig, a=dict(dnl_mean=ra[:, 0].mean(), dnl_max=ra[:, 0].max(), inl_mean=ra[:, 1].mean(), inl_max=ra[:, 1].max(), p_dnl1=float(np.mean(ra[:, 0] > 1)), p_missing=float(np.mean(ra[:, 2] <= -1))),
               b=dict(dnl_mean=rb[:, 0].mean(), dnl_max=rb[:, 0].max(), p_dnl1=float(np.mean(rb[:, 0] > 1)), p_missing=float(np.mean(rb[:, 1] <= -1))) if meas else None), open(os.path.join(OUT, 'mc.json'), 'w'), indent=1)
open(os.path.join(OUT, 'mc.log'), 'w').write('\n'.join(L) + '\n')
