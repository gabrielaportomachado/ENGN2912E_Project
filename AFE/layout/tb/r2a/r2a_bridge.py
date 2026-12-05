#!/usr/bin/env python3
"""R2A item 2, diagnosis of the 64-code steps (ESTIMATE, algebra, no simulation): the split-array bridge of the EXTRACTED adc_ch.
Reads AFE/layout/sim/flow/adc_ch.pex.spice: the DAC plate T (MSB array, the lptb.py anchor), the LSB-array node M, the bridge MIM between them, the extracted C between T and M (in parallel
with the bridge) and the extracted C from M to vss; puts them into the D2 capacitor network (AFE/adc/scripts/d2lib.Dac, nominal units) and prints the DNL at the 64-code roll-overs, then the
drawn bridge that would compensate them (D2 section 4 method, brentq on the LSB-array weight).  Compare with the measured windows of r2a_lin.py (sim/r2a/lin_<ck>_report.log).
usage: r2a_bridge.py   -> AFE/layout/sim/r2a/bridge.log"""
import os, sys, re, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(H, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'AFE/adc/scripts'))
from d2lib import Dac, dnl_inl, CU, width_for, mim_c
from scipy.optimize import brentq
PEX = os.path.join(REPO, 'AFE/layout/sim/flow/adc_ch.pex.spice'); txt = open(PEX).read().split('\n')
mims = [l.split() for l in txt if 'cap_mim' in l.lower() and not l.startswith('*')]
br = [m for m in mims if 'c_width=5.085u' in m and 'c_length=5u' in m]
T, M = br[0][1], br[0][2]                                     # X77 <T> <M> 5.085 x 5 um (the 64/63-unit bridge)
cv = lambda s: float(re.sub(r'f$', '', s)) * 1e-15
ctm = sum(cv(l.split()[3]) for l in txt if l.startswith('C') and set(l.split()[1:3]) == {T, M})
cms = sum(cv(l.split()[3]) for l in txt if l.startswith('C') and set(l.split()[1:3]) == {M, 'vss'})
L = []
def P(s): print(s); L.append(s)
P('# R2A bridge diagnosis (ESTIMATE, D2 algebra on nominal units; the first block is the PARTIAL model with the T-M and M-vss parasitics only, SUPERSEDED by the FULL NETWORK block below) from %s: bridge %s %s %s, T = %s (MSB plate), M = %s (LSB-array node)' % (os.path.relpath(PEX, REPO), br[0][0], br[0][4], br[0][5], T, M))
P('extracted C between T and M (parallel to the bridge): %.3f fF; extracted C from M to vss: %.3f fF; unit (d2lib CU) %.2f fF, nominal bridge %.2f fF' % (ctm * 1e15, cms * 1e15, CU * 1e15, Dac().cb * 1e15))
for nm, kw in (('nominal network', {}), ('+ T-M coupling', dict(cb=Dac().cb + ctm)), ('+ M-vss only', dict(cpm=cms)), ('+ T-M coupling + M-vss (as extracted)', dict(cb=Dac().cb + ctm, cpm=cms))):
    d = Dac(**kw); dn, inl, _ = dnl_inl(d.levels())
    P('%-40s DNL(B-1) at every 64-code roll-over %+.2f LSB (B = 64 .. 4032 alike) | max |DNL| %.2f | max |INL| %.2f LSB' % (nm, dn[63], np.abs(dn).max(), np.abs(inl).max()))
err = lambda cb: (lambda w: w[0][6] / w[0][0] - 64)(Dac(cb=cb, cpm=cms).weights())
cbt = brentq(err, 0.5 * CU, 3 * CU, xtol=1e-21); dn, inl, _ = dnl_inl(Dac(cb=cbt, cpm=cms).levels())
P('compensated: total bridge %.2f fF -> drawn bridge MIM %.2f fF (now %.2f fF); width at 5 um length %.3f um (now 5.085 um); residual max |DNL| %.3f LSB (nominal units, no mismatch)' %
  (cbt * 1e15, (cbt - ctm) * 1e15, Dac().cb * 1e15, width_for(cbt - ctm) * 1e6, np.abs(dn).max()))
# measured (sim/r2a/lin_typ_report.log): the T jump at the 32 odd 64-multiples (only the LSB array rolls over) is +0.65 LSB, i.e. DNL(B-1) = -0.65, not the -1.69 above:
# the algebra over-predicts. Drawn bridge that removes the MEASURED -0.65 LSB, with the algebra's sensitivity (ESTIMATE)
dm = -0.65; f0 = lambda cb: dnl_inl(Dac(cb=cb, cpm=cms).levels())[0][63]
sens = (f0(Dac().cb + ctm) - f0(Dac().cb)) / ctm; dcb = -dm / sens
P('(partial model) measured odd-64 DNL(B-1) %.2f LSB (typ, lin_typ_report.log T jump) vs algebra -1.69: the algebra over-predicts by %.1fx. Sensitivity %.2f LSB/fF -> drawn bridge %.2f fF (%+.2f fF), width ~%.3f um at 5 um (ESTIMATE; R2B must verify by simulation)' %
  (dm, f0(Dac().cb + ctm) / dm, sens * 1e-15, (Dac().cb + dcb) * 1e15, dcb * 1e15, width_for(Dac().cb + dcb) * 1e6))
# ---------------------------------------------------------------- FULL capacitance network of the two DAC plates (user request 2026-12-05): extracted vs schematic
# nodes T (MSB plate) and M (LSB-array plate) float during the conversion; every other net is driven (bottom plates by the dac_sw drivers) or AC ground (vss, supplies, comparator).
# weight of bottom net j at T: solve [[C_TT, -C_TM], [-C_TM, C_MM]] [vT, vM] = [C_jT, C_jM] (charge conservation); levels / DNL as d2lib.  Bottom nets are identified by their MIM unit count.
def net_caps(lines):
    cap = {}
    def add(a, b, c):
        if a == b: return
        k = tuple(sorted((a, b))); cap[k] = cap.get(k, 0.0) + c
    for l in lines:
        w = l.split()
        if not w or l.startswith('*'): continue
        if 'cap_mim' in l.lower():
            kw = dict(x.split('=') for x in w[4:] if '=' in x); add(w[1], w[2], mim_c(float(kw['c_width'].rstrip('u')) * 1e-6, float(kw['c_length'].rstrip('u')) * 1e-6))
        elif w[0].startswith('C') and len(w) >= 4:
            add(w[1], w[2], float(re.sub(r'f$', '', w[3])) * 1e-15)
    return cap
def network(cap, T, M, bits, dummy):
    """bits: 12 bottom nets (bit 0 .. 11), dummy: the dummy bottom net -> weights w (12), wd"""
    c = lambda a, b: cap.get(tuple(sorted((a, b))), 0.0)
    ctt = sum(v for k, v in cap.items() if T in k and M not in k); cmm = sum(v for k, v in cap.items() if M in k and T not in k); ctm = c(T, M)
    Ai = np.linalg.inv(np.array([[ctt + ctm, -ctm], [-ctm, cmm + ctm]]))
    w = np.array([(Ai @ np.array([c(b, T), c(b, M)]))[0] for b in bits]); wd = (Ai @ np.array([c(dummy, T), c(dummy, M)]))[0]
    return w, wd, dict(ctt=ctt, cmm=cmm, ctm=ctm)
def steps(w, wd):
    nb = 12; codes = np.arange(4096); bb = ((codes[:, None] >> np.arange(nb)) & 1).astype(float); lv = VDDn * (bb @ w) / (w.sum() + wd)
    dn, inl, _ = dnl_inl(lv); st = {B: -dn[B - 1] for B in range(64, 4096, 64)}
    dep = lambda B: (B & -B).bit_length() - 1
    return {b: float(np.mean([st[B] for B in st if dep(B) == b])) for b in range(6, 12)}, np.abs(dn).max(), np.abs(inl).max()
VDDn = 3.3
cnt = {}
for l in txt:
    w_ = l.split()
    if 'cap_mim' in l.lower() and not l.startswith('*'):
        for nd, o in ((w_[1], w_[2]), (w_[2], w_[1])):
            if nd in (T, M) and o not in (T, M): cnt.setdefault(nd, {}).setdefault(o, 0); cnt[nd][o] += 1
lsbn = sorted(cnt[M], key=lambda n: cnt[M][n]); msbn = sorted(cnt[T], key=lambda n: cnt[T][n])
ones = [n for n in lsbn if cnt[M][n] == 1]
# the LSB-array unit of bit 0 is driven by dac_gn[0] / dac_gp[0]; the dummy by dac_gdn
gated = lambda n, g: any(len(q.split()) > 2 and q.split()[1] == n and q.split()[2] == g for q in txt if q.startswith('X'))
b0 = [n for n in ones if gated(n, 'dac_gn[0]')]; dmy = [n for n in ones if gated(n, 'dac_gdn')]
assert len(b0) == 1 and len(dmy) == 1, (ones, b0)
bits = b0 + [n for n in lsbn if cnt[M][n] > 1] + msbn
cap = net_caps(txt); wx, wdx, cx = network(cap, T, M, bits, dmy[0])
# schematic (AFE/adc/spice/dac_units.spice + dac_sw.spice): the same MIM units, bridge c_width 5.082993 um, Cpm 2 fF (DSW_CPAR) on M, nothing else on T / M
cs = {}
for j, b in enumerate(bits): cs[tuple(sorted((b, T if j >= 6 else M)))] = (2 ** (j - 6 if j >= 6 else j)) * CU
cs[tuple(sorted((dmy[0], M)))] = CU; cs[tuple(sorted((T, M)))] = mim_c(5.082993e-6, 5e-6); cs[tuple(sorted((M, 'vss')))] = 2e-15
ws, wds, csx = network(cs, T, M, bits, dmy[0])
P('')
P('FULL NETWORK of the DAC plates (every MIM and every extracted coupling capacitance on T and M; other nets = driven or AC ground): extracted vs schematic')
P('  bottom nets: bit 0..11 = %s, dummy %s' % (' '.join(bits), dmy[0]))
P('  C on T: extracted %.2f fF (schematic %.2f) | C on M: extracted %.2f fF (schematic %.2f) | T-M: extracted %.2f fF (schematic %.2f)' % (cx['ctt'] * 1e15, csx['ctt'] * 1e15, cx['cmm'] * 1e15, csx['cmm'] * 1e15, cx['ctm'] * 1e15, csx['ctm'] * 1e15))
c_ = lambda a, b: cap.get(tuple(sorted((a, b))), 0.0)
P('  coupling of every bottom net to its OWN plate beyond its MIM units (extracted parasitic, fF; per unit):')
for j, b in enumerate(bits):
    pl = T if j >= 6 else M; nu = cnt[pl][b]; par = c_(b, pl) - nu * CU
    P('    bit %2d (%2d units on %s): parasitic to own plate %+.3f fF (%.3f fF / unit = %.2f %% of a unit), to the OTHER plate %.3f fF' % (j, nu, 'T' if pl == T else 'M', par * 1e15, par / nu * 1e15, par / nu / CU * 100, c_(b, M if pl == T else T) * 1e15))
P('    dummy (1 unit on M): parasitic %+.3f fF, to T %.3f fF' % ((c_(dmy[0], M) - CU) * 1e15, c_(dmy[0], T) * 1e15))
w64 = lambda w, wd: 64 * w[6] / w[6]                                       # (unused)
for nm, w, wd in (('schematic', ws, wds), ('extracted', wx, wdx)):
    r = w / w[6] * 64                                                        # weights in LSB, bit 6 = 64
    st, dm, im = steps(w, wd)
    P('  %-10s weights / ideal - 1 [%%], bit 0..11: %s | LSB array (bits 0-5 + 1 LSB) vs bit 6: %+.3f LSB' % (nm, ' '.join('%+.2f' % ((r[j] / 2 ** j - 1) * 100) for j in range(12)), (r[:6].sum() + r[0]) - 64))
    P('  %-10s predicted step at the carries (= -DNL(B-1)), mean by the bit that turns on, bit 6..11 [LSB]: %s | max |DNL| %.2f, max |INL| %.2f LSB' % (nm, ' '.join('%d: %+.2f' % (b, st[b]) for b in range(6, 12)), dm, im))
P('  MEASURED (closed-loop, extracted adc_ch, typ, lin_typ_report.log): local step from the codes bit 6..10: +0.58 +1.91 +2.00 +2.00 +1.81; T jump bit 6..11: +0.65 +1.93 +2.47 +2.82 +2.50 +1.52')
# trims (ESTIMATE): (1) bridge alone: the bridge value that nulls the bit-6 step; (2) what the bridge cannot do: the residual steps at bits 7-11
def with_bridge(cb):
    q = dict(cap); q[tuple(sorted((T, M)))] = cb + (c_(T, M) - mim_c(5.085e-6, 5e-6)); return network(q, T, M, bits, dmy[0])
cb0 = mim_c(5.085e-6, 5e-6); f6 = lambda cb: steps(*with_bridge(cb)[:2])[0][6]
cbt = brentq(f6, 0.9 * cb0, 1.1 * cb0, xtol=1e-20); st, dm, im = steps(*with_bridge(cbt)[:2])
P('  TRIM 1, bridge only: drawn bridge %.2f fF -> %.2f fF (%+.2f fF, %+.2f %%), c_width %.3f -> %.3f um: steps bit 6..11 then %s LSB, max |DNL| %.2f (ESTIMATE, nominal units)' %
  (cb0 * 1e15, cbt * 1e15, (cbt - cb0) * 1e15, (cbt / cb0 - 1) * 100, 5.085, width_for(cbt) * 1e6, ' '.join('%+.2f' % st[b] for b in range(6, 12)), dm))
# (2) per-bit: the extra capacitance each MSB bit needs on T so that the weights are binary (bit 6 the reference): dC_k = (2^(k-6) w6 - w_k) / (dw_k/dC)
need = []
for k in range(7, 12):
    need.append((2 ** (k - 6) * wx[6] - wx[k]) / wx[k] * c_(bits[k], T))
P('  TRIM 2, MSB array (bits 7-11 against bit 6): capacitance each bit would need ADDED to T (or bit 6 / the LSB side reduced): %s fF, i.e. %s %% of the bit (ESTIMATE)' %
  (' '.join('b%d %+.2f' % (k, x * 1e15) for k, x in zip(range(7, 12), need)), ' '.join('%+.2f' % (x / c_(bits[k], T) * 100) for k, x in zip(range(7, 12), need))))
# TRIM 3 (ESTIMATE): bit-6 unit smaller by d6 (it carries 2.28 % parasitic against ~1.0-1.3 % for bits 7-11) + the bridge re-solved for a zero bit-6 step
def trimmed(d6, cb):
    q = dict(cap); k6 = tuple(sorted((bits[6], T))); q[k6] = q[k6] - d6; q[tuple(sorted((T, M)))] = cb + (c_(T, M) - cb0); return network(q, T, M, bits, dmy[0])
def best_cb(d6): return brentq(lambda cb: steps(*trimmed(d6, cb)[:2])[0][6], 0.9 * cb0, 1.1 * cb0, xtol=1e-20)
from scipy.optimize import minimize_scalar
obj = lambda d6: max(abs(v) for v in steps(*trimmed(d6, best_cb(d6))[:2])[0].values())
o = minimize_scalar(obj, bounds=(0, 2e-15), method='bounded', options=dict(xatol=1e-19)); d6 = o.x; cb3 = best_cb(d6); st, dm, im = steps(*trimmed(d6, cb3)[:2])
P('  TRIM 3, bit-6 unit -%.2f fF (c_width 5.000 -> %.3f um) + bridge %.2f fF (c_width %.3f um): steps bit 6..11 %s LSB, max |DNL| %.2f, max |INL| %.2f LSB (ESTIMATE, nominal units; the LSB-array bits 0 / 3 keep +4.4 / +5.7 %% = 0.04 / 0.46 LSB)' %
  (d6 * 1e15, width_for(CU - d6) * 1e6, cb3 * 1e15, width_for(cb3) * 1e6, ' '.join('%+.2f' % st[b] for b in range(6, 12)), dm, im))
open(os.path.join(REPO, 'AFE/layout/sim/r2a/bridge.log'), 'w').write('\n'.join(L) + '\n')
