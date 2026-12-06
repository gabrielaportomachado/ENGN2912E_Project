#!/usr/bin/env python3
"""R2B step 2: capacitor trims of the split DAC from the FULL extracted capacitance network of the two DAC plates (method of R2A r2a_bridge.py, FULL NETWORK block; ESTIMATE = algebra,
no transient).  Nodes T (MSB plate) and M (LSB-array plate) float during the conversion, every other net is driven or AC ground; weight of bottom net j at T from
[[C_TT, -C_TM], [-C_TM, C_MM]] [vT, vM] = [C_jT, C_jM].  Steps at the 64-code carries (= -DNL(B-1)) by the bit that turns on, as r2a_bridge.py.
Then the trim: unknowns = the MIM capacitance of bits 7..11 and of the bridge (bit 6 = the reference: its single 5 x 5 um unit is the PDK minimum, nothing can be made smaller),
solved (Newton on the network) for binary MSB weights and a zero bit-6 step (LSB array + 1 LSB = bit 6), then QUANTISED to the 5 nm grid PER UNIT: every unit of a bit gets the base
size or one grid step more, so that bit 11's weight can be set to 0.003 % (one unit, 5 nm) although one grid step on all units is 0.1 %.  Bits whose units sit in runs of >= 2 are
trimmed in width (c_width); the single-unit runs (bit 7, the bridge) in length (c_length, into the channel between rows 3 and 4), the bridge in width while it is wider than 5 um.  The capacitance change of a width change uses the PDK formula (d2lib.mim_c, area + perimeter),
assuming the extracted parasitics stay (verified by the next extraction: the loop of the R2B prompt).
usage: r2b_bridge.py <adc_ch.pex.spice> [<widths.json now drawn>] [--out <widths.json proposed>] [--tag <name>]
  widths.json = {"b6": [w, ...], ..., "br": [w]} in um, per unit in drawing order (dac_lib.UW); missing = 5.0 (bridge 5.085), i.e. the R2A layout
  -> AFE/layout/sim/r2b/bridge_<tag>.log"""
import os, sys, re, json, argparse, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(H, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'AFE/adc/scripts'))
from d2lib import dnl_inl, CU, mim_c
ap = argparse.ArgumentParser(); ap.add_argument('pex'); ap.add_argument('widths', nargs='?'); ap.add_argument('--out'); ap.add_argument('--tag', default='now')
ap.add_argument('--b6', action='store_true', help='R2B3: the bridge is at its 5 x 5 um minimum and the LSB array is still too heavy (bit 3 couples to T): grow bit 6 (length) and take the LSB-array sum S = bits 0..5 + bit 0 as the reference; unknowns bits 6..11, no bridge trim')
ap.add_argument('--lsb3', action='store_true', help='also trim bit 3 (its direct coupling to T)')
a = ap.parse_args()
txt = open(a.pex).read().split('\n'); L = []
def P(s): print(s); L.append(s)
GRID = 0.005; ULEN = 5e-6
mims = [l.split() for l in txt if 'cap_mim' in l.lower() and not l.startswith('*')]
cnt = {}
for w_ in mims:
    for nd in (w_[1], w_[2]): cnt[nd] = cnt.get(nd, 0) + 1
T, M = sorted(cnt, key=lambda n: -cnt[n])[:2]                       # the two plates carry 64 + 1 and 65 + 1 MIM terminals
br = [m for m in mims if {m[1], m[2]} == {T, M}]; assert len(br) == 1, br
if br[0][1] != T: T, M = M, T                                        # bridge: top plate (terminal 1) = t
def kw(m): return dict(x.split('=') for x in m[4:] if '=' in x)
def net_caps(lines):
    cap = {}
    def add(x, y, c):
        if x == y: return
        k = tuple(sorted((x, y))); cap[k] = cap.get(k, 0.0) + c
    for l in lines:
        w = l.split()
        if not w or l.startswith('*'): continue
        if 'cap_mim' in l.lower():
            q = kw(w); add(w[1], w[2], mim_c(float(q['c_length'].rstrip('u')) * 1e-6, float(q['c_width'].rstrip('u')) * 1e-6))
        elif w[0].startswith('C') and len(w) >= 4:
            add(w[1], w[2], float(re.sub(r'f$', '', w[3])) * 1e-15)
    return cap
cap = net_caps(txt)
units = {}
for m in mims:
    for nd, o in ((m[1], m[2]), (m[2], m[1])):
        if nd in (T, M) and o not in (T, M): units.setdefault(nd, {}).setdefault(o, []).append((float(kw(m)['c_width'].rstrip('u')), float(kw(m)['c_length'].rstrip('u'))))
lsbn = sorted(units[M], key=lambda n: len(units[M][n])); msbn = sorted(units[T], key=lambda n: len(units[T][n]))
gated = lambda n, g: any(len(q.split()) > 2 and q.split()[1] == n and q.split()[2] == g for q in txt if q.startswith('X'))
ones = [n for n in lsbn if len(units[M][n]) == 1]
b0 = [n for n in ones if gated(n, 'dac_gn[0]')]; dmy = [n for n in ones if gated(n, 'dac_gdn')]; assert len(b0) == 1 and len(dmy) == 1, ones
bits = b0 + [n for n in lsbn if len(units[M][n]) > 1] + msbn; assert len(bits) == 12
c_ = lambda q, x, y: q.get(tuple(sorted((x, y))), 0.0)


def network(q):
    ctt = sum(v for k, v in q.items() if T in k and M not in k); cmm = sum(v for k, v in q.items() if M in k and T not in k); ctm = c_(q, T, M)
    Ai = np.linalg.inv(np.array([[ctt + ctm, -ctm], [-ctm, cmm + ctm]]))
    w = np.array([(Ai @ np.array([c_(q, b, T), c_(q, b, M)]))[0] for b in bits]); wd = (Ai @ np.array([c_(q, dmy[0], T), c_(q, dmy[0], M)]))[0]
    return w, wd


def steps(w, wd):
    codes = np.arange(4096); bb = ((codes[:, None] >> np.arange(12)) & 1).astype(float); lv = 3.3 * (bb @ w) / (w.sum() + wd)
    dn, inl, _ = dnl_inl(lv); st = {B: -dn[B - 1] for B in range(64, 4096, 64)}
    dep = lambda B: (B & -B).bit_length() - 1
    return {b: float(np.mean([st[B] for B in st if dep(B) == b])) for b in range(6, 12)}, float(np.abs(dn).max()), float(np.abs(inl).max()), dn


def report(nm, q):
    w, wd = network(q); r = w / w[6] * 64; st, dm, im, dn = steps(w, wd)
    P('  %-12s weights / ideal - 1 [%%] (bit 6 = reference), bit 0..11: %s' % (nm, ' '.join('%+.3f' % ((r[j] / 2 ** j - 1) * 100) for j in range(12))))
    P('  %-12s step at the 64-carries by the bit that turns on, bit 6..11 [LSB]: %s | max |step| %.3f | max |DNL| %.2f (LSB-array carries included), max |INL| %.2f LSB' %
      (nm, ' '.join('%d: %+.3f' % (b, st[b]) for b in range(6, 12)), max(abs(v) for v in st.values()), dm, im))
    return st


P('# R2B bridge / trim analysis (ESTIMATE: D2 charge algebra on the extracted network, nominal units, no mismatch) of %s; T = %s, M = %s, bridge %s %s' % (os.path.relpath(a.pex, REPO), T, M, br[0][0], ' '.join(br[0][4:6])))
P('  bottom nets bit 0..11: %s, dummy %s' % (' '.join(bits), dmy[0]))
P('  drawn MIM sizes per bit [um] (c_width x c_length, from the netlist): %s; bridge %s x %s' % (' | '.join('b%d %s' % (j, ','.join('%gx%g' % x for x in sorted(set(units[T if j >= 6 else M][b])))) for j, b in enumerate(bits)), kw(br[0])['c_width'], kw(br[0])['c_length']))
for j, b in enumerate(bits):
    pl = T if j >= 6 else M; nu = len(units[pl][b]); mimc = sum(mim_c(x[1] * 1e-6, x[0] * 1e-6) for x in units[pl][b]); par = c_(cap, b, pl) - mimc
    P('    bit %2d (%2d units on %s): MIM %.3f fF, parasitic to own plate %+.3f fF (%.3f fF / unit), to the other plate %.3f fF' % (j, nu, 'T' if pl == T else 'M', mimc * 1e15, par * 1e15, par / nu * 1e15, c_(cap, b, M if pl == T else T) * 1e15))
st0 = report('as extracted', cap)
# ---- solve: x = dC [F] for bits 7..11 (+ bit 3 with --lsb3) and the bridge
K0 = 6 if a.b6 else 7                                               # first trimmed MSB-half bit
var = [bits[k] for k in range(K0, 12)] + (['b3'] if a.lsb3 else []) + ([] if a.b6 else ['br'])
def applied(x):
    q = dict(cap)
    for v, dx in zip(var, x):
        if v == 'br': k = tuple(sorted((T, M)))
        elif v == 'b3': k = tuple(sorted((bits[3], M)))
        else: k = tuple(sorted((v, T)))
        q[k] = q[k] + dx
    return q
def resid(x):
    w, wd = network(applied(x)); r = w / w[6] * 64
    if a.b6:                                                           # reference = the LSB array itself: S = bits 0..5 + one more LSB (bit 0) = what bit 6 must weigh; bit k = 2^(k-6) S
        S = w[:6].sum() + w[0]
        return np.array([w[k] / (S * 2 ** (k - 6)) - 1 for k in range(6, 12)])
    e = [r[k] / 2 ** k - 1 for k in range(7, 12)]
    if a.lsb3: e.append(r[3] / 8 - 1)
    e.append((r[:6].sum() + r[0]) / 64 - 1)                           # LSB array + 1 LSB (bit 0) against bit 6 = 64 LSB: zero step at the odd 64-multiples
    return np.array(e)
x = np.zeros(len(var))
for it in range(8):
    f = resid(x); J = np.zeros((len(f), len(var))); h = 1e-17
    for i in range(len(var)):
        d = np.zeros(len(var)); d[i] = h; J[:, i] = (resid(x + d) - f) / h
    x = x - np.linalg.solve(J, f)
    if np.abs(f).max() < 1e-9: break
P('  continuous solution (dC of the MIMs, bit 6 fixed): %s' % ' '.join('%s %+.3f fF' % (v if v in ('br', 'b3') else 'b%d' % (K0 + i), dx * 1e15) for i, (v, dx) in enumerate(zip(var, x))))
report('continuous', applied(x))
# ---- quantise per unit: current sizes + n grid steps distributed over the units (width for runs >= 2, length for the single-unit runs b7 / br; bridge width first while > 5 um)
SINGLE = ('b6', 'b7', 'br')
prop, xq = {}, []
if a.b6:                                                                    # bridge untouched: keep the drawn size in the proposal (a net missing from it would revert to 5.085)
    _bw, _bl = float(kw(br[0])['c_width'].rstrip('u')), float(kw(br[0])['c_length'].rstrip('u')); prop['br'] = [_bw if abs(_bl - 5.0) < 1e-9 else [_bw, _bl]]
for i, (v, dx) in enumerate(zip(var, x)):
    key = 'br' if v == 'br' else ('b3' if v == 'b3' else 'b%d' % (K0 + i))
    if key == 'br': ws = [(float(kw(br[0])['c_width'].rstrip('u')), float(kw(br[0])['c_length'].rstrip('u')))]
    else: ws = sorted(units[T if int(key[1:]) >= 6 else M][bits[int(key[1:])]])
    nu = len(ws); new = [list(u) for u in ws]; done = 0.0; nsteps = 0
    def cof(u): return mim_c(u[1] * 1e-6, u[0] * 1e-6)
    # greedy: one grid step at a time on the unit with the fewest steps so far, in the dimension allowed, until the next step would overshoot by more than half a step
    cnt_ = [0] * nu
    sg = 1 if dx >= 0 else -1
    while True:
        j = min(range(nu), key=lambda q: (cnt_[q], q))
        u = new[j]
        if key in SINGLE:
            dim = 0 if (key == 'br' and (u[0] > 5.0 + 1e-9 or sg > 0 and False)) else 1
            if key == 'br' and sg < 0 and u[0] <= 5.0 + 1e-9 and u[1] <= 5.0 + 1e-9: break
            if key == 'br' and sg > 0: dim = 1 if u[0] >= 5.085 - 1e-9 else 0
            if key == 'br' and sg < 0: dim = 1 if u[1] > 5.0 + 1e-9 else 0
            if key == 'b7': dim = 1
            if key == 'b6': dim = 1                                        # the single bit-6 unit sits alone in row 3: it grows in LENGTH into the channel, like b7 (MIMTM.1 forbids width)
        else:
            dim = 0
        t = list(u); t[dim] = round(t[dim] + sg * GRID, 3)
        if t[dim] < 5.0 - 1e-9: break
        dc = cof(t) - cof(u)
        if abs(done + dc - dx) >= abs(done - dx): break
        new[j] = t; done += dc; cnt_[j] += 1; nsteps += 1
    prop[key] = [u[0] if abs(u[1] - 5.0) < 1e-9 else [u[0], u[1]] for u in new]; xq.append(done)
    P('    %-3s %2d units: dC %+.3f fF -> %+d grid steps, sizes %s um (dC drawn %+.3f fF)' % (key, nu, dx * 1e15, sg * nsteps, ', '.join('%gx%g (%d)' % (uu[0], uu[1], sum(1 for q in new if tuple(q) == uu)) for uu in sorted(set(map(tuple, new)))), done * 1e15))
st = report('quantised', applied(np.array(xq)))
P('  VERDICT (algebra): max |step| as extracted %.3f LSB -> proposed %.3f LSB (target <= 0.2)' % (max(abs(v) for v in st0.values()), max(abs(v) for v in st.values())))
if a.out:
    json.dump(prop, open(a.out, 'w'), indent=1); P('  proposed widths -> %s' % a.out)
os.makedirs(os.path.join(REPO, 'AFE/layout/sim/r2b'), exist_ok=True)
open(os.path.join(REPO, 'AFE/layout/sim/r2b/bridge_%s.log' % a.tag), 'w').write('\n'.join(L) + '\n')
