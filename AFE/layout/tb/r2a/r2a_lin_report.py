#!/usr/bin/env python3
"""R2A item 2: evaluation of r2a_lin.py ($AFE_SCRATCH/r2a/lin_<ck>.npz) -> sim/r2a/lin_<ck>_report.log + lin_<ck>.json.  No simulation.
Definitions (LSB = VDD/4096; ideal transition to code k at k LSB; e = code + 0.5 - Vin/LSB = code centre minus input):
  offset        code - ideal code (floor(Vin/LSB)), mean over 1.15 .. 2.05 V (the L1b code_offset_lsb definition) and over 0.1 .. 2.05 V
  T             sub-LSB level of the transition tested at trial 12 minus its ideal value (x2_adc.trans_err; constant comparator threshold assumed)
  gain error    -slope of T(Vin) x LSB x 100 % (L1b definition), fitted over 1.15 .. 2.05 V and over 0.1 .. 2.05 V
  INL (T)       max |T - mean T| (beyond a fixed offset; L1b inl_lo_lsb definition) over 1.15 .. 2.05 V, 0.1 .. 2.05 V and 0.03 .. VDD-0.03; and beyond a best-fit line (offset + gain) over the same ranges
  transitions   code-based, dense windows: level of k-1 -> k = midpoint between the highest input with code < k and the lowest with code >= k (+-0.125 LSB)
  INL (codes)   transition level / LSB - k minus the best-fit line through all window transitions in the range (and beyond the fixed offset only)
  DNL           (t[k+1] - t[k]) / LSB - 1 for every code k with both transitions inside one window (+-0.18 LSB resolution)
  missing code  a code that never appears although the window shows codes on both sides (width < 0.25 LSB, the window pitch)
  STEP (x2_inl_step / tb_adc_steps definition, at the 512-multiples): mean(e | code >= B) - mean(e | code < B) over the 16 step inputs (+-0.15 LSB)
  STEP (local, every 64-multiple): shift of the local transition line across the carry B, from the window transitions: mean(t_k/LSB - k | k < B, t_k below the transition into B)
                minus mean(t_k/LSB - k | k > B, t_k above it); same sign as the definition above (positive = codes above B come early; +n = about n missing codes); +-0.18 LSB.
                Cross-check: the jump of T (residue-based, constant-threshold model) between the last conversion below B and the first at or above B in the window.
usage: r2a_lin_report.py <ck>"""
import os, sys, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('R2A_OUT') or os.path.normpath(os.path.join(H, '..', '..', 'sim', 'r2a')); BIG = os.environ.get('R2A_BIG') or os.path.join(os.environ.get('AFE_SCRATCH', '/tmp/rev2_scratch'), 'r2a')
OFF = {'typ': 14.3, 'ff85': 18.1, 'ss-40': 11.3}
ck = sys.argv[1]; vdd = 3.3; lsb = vdd / 4096
z = np.load(os.path.join(BIG, 'lin_%s.npz' % ck)); d1 = z['d1']; d2 = z['d2'] if 'd2' in z else np.zeros((0, 4)); b2 = z['b2'] if 'b2' in z else np.zeros(0)
L = []; J = {}
def P(s): print(s); L.append(s)
ok1 = d1[:, 1] >= 0; ok2 = d2[:, 1] >= 0
P('# R2A lin report %s: stage 1 %d conversions (%d failed), stage 2 %d conversions (%d failed); source %s, log AFE/layout/sim/r2a/lin_%s.log' % (ck, len(d1), (~ok1).sum(), len(d2), (~ok2).sum(), os.path.join(BIG, 'lin_%s.npz' % ck), ck))
v, c, t = d1[ok1, 0], d1[ok1, 1], d1[ok1, 2]
# 512-multiple step inputs (same formula as r2a_lin.stage1_inputs)
k = np.arange(-8, 8); stepset = {B: (B + OFF[ck] + 5 * k + 2.5 + 0.31 * np.sin(1.3 * k)) * lsb for B in range(512, 4096, 512)}
# ---- offset, gain, INL from T
ci = np.floor(v / lsb); sat = (c <= 0) | (c >= 4095); e = c + 0.5 - v / lsb
R = {'1.15-2.05 V': (v >= 1.15) & (v < 2.05) & ~sat, '0.1-2.05 V': (v >= 0.1) & (v < 2.05) & ~sat, 'whole range 0.03-3.27 V (unsaturated codes)': (v >= 0.03) & (v <= vdd - 0.03) & ~sat}
for nm, m in R.items():
    tm = t[m].mean(); p = np.polyfit(v[m] - vdd / 2, t[m], 1); res = t[m] - np.polyval(p, v[m] - vdd / 2)
    J['T_' + nm] = dict(code_offset=float(np.mean((c - ci)[m])), t_offset=float(tm), gain_err_pct=float(-p[0] * lsb * 100), inl_fixed=float(np.abs(t[m] - tm).max()), inl_fit=float(np.abs(res).max()),
                        inl_fixed_at=float(v[m][np.argmax(np.abs(t[m] - tm))]), n=int(m.sum()))
    q = J['T_' + nm]
    P('%-44s n %3d | code offset %+.2f LSB, T offset %+.2f LSB | gain error %+.3f %% | INL (T) beyond the fixed offset %.2f LSB (at %.3f V), beyond offset + gain %.2f LSB' %
      ('T-based, ' + nm, q['n'], q['code_offset'], q['t_offset'], q['gain_err_pct'], q['inl_fixed'], q['inl_fixed_at'], q['inl_fit']))
for nm, m in R.items():                      # code-based (contains the code-dependent comparator threshold; +-0.5 LSB quantisation removed as in L1b inl_code_lo_lsb)
    em = e[m]; p = np.polyfit(v[m] - vdd / 2, em, 1); res = em - np.polyval(p, v[m] - vdd / 2)
    J['E_' + nm] = dict(inl_fixed=float(max(0.0, np.abs(em - em.mean()).max() - 0.5)), inl_fit=float(max(0.0, np.abs(res).max() - 0.5)), at=float(v[m][np.argmax(np.abs(em - em.mean()))]))
    q = J['E_' + nm]
    P('%-44s        | INL (codes, e = code + 0.5 - Vin/LSB, less 0.5 LSB quantisation) beyond the fixed offset %.2f LSB (at %.3f V), beyond offset + gain %.2f LSB' % ('code-based, ' + nm, q['inl_fixed'], q['at'], q['inl_fit']))
top = [(x, float(t[np.argmin(np.abs(v - x))] - J['T_1.15-2.05 V']['t_offset'])) for x in (2.10, 2.15, 2.4, 2.7, 3.0, 3.2)]
P('top-of-range plate error T - mean(T, 1.15-2.05 V): ' + ', '.join('%.2f V %+.2f' % a for a in top) + ' LSB'); J['top'] = top
# ---- steps at the 512-multiples (x2_inl_step definition)
J['step512'] = {}
for B, vs in stepset.items():
    idx = [int(np.argmin(np.abs(d1[:, 0] - x))) for x in vs]; r = d1[idx]; r = r[r[:, 1] >= 0]
    ee = r[:, 1] + 0.5 - r[:, 0] / lsb; lo = r[:, 1] < B
    if lo.sum() < 3 or (~lo).sum() < 3: P('STEP512 %d: inputs do not straddle (codes %d..%d)' % (B, r[:, 1].min(), r[:, 1].max())); continue
    s = ee[~lo].mean() - ee[lo].mean(); J['step512'][B] = float(s)
    P('STEP (x2_inl_step definition) boundary %4d: %d below (%d..%d), %d above (%d..%d): e below %+.2f, above %+.2f -> step %+.2f LSB' % (B, lo.sum(), r[lo, 1].min(), r[lo, 1].max(), (~lo).sum(), r[~lo, 1].min(), r[~lo, 1].max(), ee[lo].mean(), ee[~lo].mean(), s))
# ---- dense windows
J['dnl'] = {}; J['local_step'] = {}; J['missing'] = []; trans = {}; nonmono = 0
for B in sorted(set(b2.astype(int))):
    m = (b2 == B) & ok2; vv, cc = d2[m, 0], d2[m, 1]; o = np.argsort(vv); vv, cc = vv[o], cc[o]
    if len(vv) == 0: continue
    nonmono += int(np.sum(np.diff(cc) < 0)); tw = {}
    for i in range(len(vv) - 1):
        if cc[i + 1] > cc[i]:
            for kk in range(int(cc[i]) + 1, int(cc[i + 1]) + 1): tw[kk] = 0.5 * (vv[i] + vv[i + 1])
            if cc[i + 1] - cc[i] >= 2: J['missing'] += list(range(int(cc[i]) + 1, int(cc[i + 1])))
    trans.update(tw)
    for kk in tw:
        if kk + 1 in tw and tw[kk + 1] > tw[kk]: J['dnl'][kk] = (tw[kk + 1] - tw[kk]) / lsb - 1
        elif kk + 1 in tw: J['dnl'][kk] = -1.0
    if B in tw:
        lo_ = [x / lsb - kk for kk, x in tw.items() if kk < B and x < tw[B] - 1e-3 * lsb]; hi_ = [x / lsb - kk for kk, x in tw.items() if kk > B and x > tw[B] + 1e-3 * lsb]
        if lo_ and hi_: J['local_step'][B] = float(np.mean(lo_) - np.mean(hi_))
        tt = d2[m, 2][o]; ib = np.where(cc >= B)[0]
        if len(ib) and ib[0] > 0: J.setdefault('tjump', {})[B] = float(tt[ib[0] - 1] - tt[ib[0]])
J['missing'] = sorted(set(J['missing']))
if trans:
    kk = np.array(sorted(trans)); tl = np.array([trans[x] for x in kk]) / lsb - kk
    for nm, m in (('whole range', np.ones(len(kk), bool)), ('below 2.05 V', np.array([trans[x] < 2.05 for x in kk])), ('1.15-2.05 V', np.array([1.15 <= trans[x] < 2.05 for x in kk]))):
        if m.sum() < 3: continue
        p = np.polyfit(kk[m], tl[m], 1); res = tl[m] - np.polyval(p, kk[m])
        J['INLcodes_' + nm] = dict(fixed=float(np.abs(tl[m] - tl[m].mean()).max()), fit=float(np.abs(res).max()), at=int(kk[m][np.argmax(np.abs(res))]), n=int(m.sum()), gain_err_pct=float(-p[0] * 100))
        q = J['INLcodes_' + nm]
        P('INL from the window transitions, %-12s: %3d transitions | beyond the fixed offset %.2f LSB | beyond offset + gain %.2f LSB (worst at code %d) | gain error of the fit %+.3f %%' % (nm, q['n'], q['fixed'], q['fit'], q['at'], q['gain_err_pct']))
dn = J['dnl']
if dn:
    ks = sorted(dn); a = np.array([dn[x] for x in ks]); w = int(np.argmax(np.abs(a)))
    big = [(x, dn[x]) for x in ks if abs(dn[x]) > 0.5]
    P('DNL (window codes): %d codes measured; max |DNL| %.2f LSB at code %d; min %.2f max %+.2f; codes with |DNL| > 0.5: %s' % (len(ks), abs(a[w]), ks[w], a.min(), a.max(), ', '.join('%d:%+.2f' % q for q in big) or 'none'))
    lo = [dn[x] for x in ks if trans.get(x, 9) < 2.05]
    if lo: P('DNL below 2.05 V: max |DNL| %.2f LSB over %d codes' % (max(abs(x) for x in lo), len(lo)))
P('missing codes in the windows: %s | non-monotonic neighbour pairs in the windows: %d' % (J['missing'] or 'none', nonmono))
ls = J['local_step']
if ls:
    P('LOCAL STEP (transition-line shift across the carry) at the 64-multiples [LSB]: ' + ' '.join('%d:%+.2f' % (B, ls[B]) for B in sorted(ls)))
    tj = J.get('tjump', {}); P('T jump across the carry (cross-check) [LSB]: ' + ' '.join('%d:%+.2f' % (B, tj[B]) for B in sorted(tj)))
    if tj:
        dep = lambda B: (int(B) & -int(B)).bit_length() - 1          # highest bit that turns on at the carry B (6 = only the LSB array rolls over)
        P('T jump by carry depth (bit that turns on at B; mean / min / max over the boundaries) [LSB]: ' + ', '.join('bit %d (%d): %+.2f / %+.2f / %+.2f' % (b, len(g), np.mean(g), min(g), max(g))
          for b in range(6, 12) for g in [[tj[B] for B in tj if dep(B) == b]] if g))
        J['tjump_depth'] = {b: float(np.mean([tj[B] for B in tj if dep(B) == b])) for b in range(6, 12) if any(dep(B) == b for B in tj)}
        P('LOCAL STEP (codes) by carry depth [LSB]: ' + ', '.join('bit %d (%d): %+.2f / %+.2f / %+.2f' % (b, len(g), np.mean(g), min(g), max(g))
          for b in range(6, 12) for g in [[ls[B] for B in ls if dep(B) == b]] if g))
        J['lstep_depth'] = {b: float(np.mean([ls[B] for B in ls if dep(B) == b])) for b in range(6, 12) if any(dep(B) == b for B in ls)}
    a = np.array([ls[B] for B in sorted(ls)]); i = int(np.argmax(np.abs(a)))
    big = sorted(ls, key=lambda B: -abs(ls[B]))[:8]
    P('LOCAL STEP: %d boundaries, max |step| %.2f LSB at %d; |step| > 0.5 LSB at %d boundaries; largest: %s; at the 512-multiples: %s' %
      (len(a), abs(a[i]), sorted(ls)[i], int((np.abs(a) > 0.5).sum()), ', '.join('%d:%+.2f' % (B, ls[B]) for B in big), ', '.join('%d:%+.2f' % (B, ls[B]) for B in sorted(ls) if B % 512 == 0)))
J['nonmono'] = nonmono; J['n1'] = int(len(d1)); J['n2'] = int(len(d2)); J['failed'] = int((~ok1).sum() + (~ok2).sum())
json.dump({kk_: ({str(a): b for a, b in vv_.items()} if isinstance(vv_, dict) else vv_) for kk_, vv_ in J.items()}, open(os.path.join(OUT, 'lin_%s.json' % ck), 'w'), indent=1, default=float)
open(os.path.join(OUT, 'lin_%s_report.log' % ck), 'w').write('\n'.join(L) + '\n')
