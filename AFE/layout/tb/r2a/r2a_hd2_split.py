#!/usr/bin/env python3
"""R2A addition: how much of the settled chain's HD2 comes from the ADC's top-of-range error?  No simulation.
The settled chain record ($AFE_SCRATCH/r2a/chain_<ck>_N<N>_settled.npz: amplifier output vo at the sampling instants and the simulated codes) is replayed through the MEASURED static
transfer of the same extracted ADC at the same corner ($AFE_SCRATCH/r2a/lin_<ck>.npz, r2a_lin.py: stage 1 = coarse sweep over the whole range, stage 2 = dense windows):
  e(v) = code + 0.5 - v / LSB, interpolated over v (code_pred = round(v / LSB - 0.5 + e(v)))
  A  full measured e(v)
  B  e(v) above 2.05 V replaced by the straight line fitted over 1.15 .. 2.05 V (the top-of-range error removed, everything else kept)
  C  e(v) = that straight line everywhere (offset + gain only)
and the spectrum (coherent, M of N) of each is compared with the simulated chain codes and the ideal quantiser.
usage: r2a_hd2_split.py <ck> [N=128]   -> sim/r2a/hd2_split_<ck>.log"""
import os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.normpath(os.path.join(H, '..', '..', 'sim', 'r2a')); BIG = os.path.join(os.environ.get('AFE_SCRATCH', '/tmp/rev2_scratch'), 'r2a')
sys.path.insert(0, H)
from r2a_enob import spectrum
ck = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 128; lsb = 3.3 / 4096
z = np.load(os.path.join(BIG, 'chain_%s_N%d_settled.npz' % (ck, N))); c, vo, M = z['codes'], z['vo'], int(z['M'])
lz = np.load(os.path.join(BIG, 'lin_%s.npz' % ck)); d = np.concatenate([lz['d1'], lz['d2']]); d = d[d[:, 1] >= 0]; d = d[np.argsort(d[:, 0])]
v, e = d[:, 0], d[:, 1] + 0.5 - d[:, 0] / lsb
fit = (v >= 1.15) & (v < 2.05); p = np.polyfit(v[fit], e[fit], 1)
eA = lambda x: np.interp(x, v, e)
eB = lambda x: np.where(x < 2.05, eA(x), np.polyval(p, x))
eC = lambda x: np.polyval(p, x)
L = []
def P(s): print(s); L.append(s)
P('# R2A HD2 split %s: settled chain record chain_%s_N%d_settled.npz (amplifier output %.3f .. %.3f V, mean %.3f V) replayed through the measured static transfer lin_%s.npz (%d conversions)' %
  (ck, ck, N, vo.min(), vo.max(), vo.mean(), ck, len(d)))
P('measured static error e(v) - line(1.15-2.05 V) over the record range: at 2.05 / 2.15 / 2.25 / 2.35 / 2.42 V: ' + ' / '.join('%+.2f' % (eA(x) - np.polyval(p, x)) for x in (2.05, 2.15, 2.25, 2.35, 2.42)) + ' LSB')
rows = [('simulated chain codes (closed loop, extracted ADC)', c.astype(float)),
        ('A: static replay, full measured transfer', np.round(vo / lsb - 0.5 + eA(vo))),
        ('B: static replay, top-of-range error (> 2.05 V) removed', np.round(vo / lsb - 0.5 + eB(vo))),
        ('C: static replay, offset + gain only', np.round(vo / lsb - 0.5 + eC(vo))),
        ('ideal 12-bit quantiser', np.floor(vo / lsb))]
res = {}
for nm, q in rows:
    s = spectrum((q + 0.5) * lsb, M); res[nm] = s
    P('%-58s SNDR %6.2f dB, SFDR %6.2f dB (spur bin %d), HD2 %6.1f dBc, HD3 %6.1f dBc' % (nm, s['sndr'], s['sfdr'], s['spur_bin'], s['hd2'], s['hd3']))
a, b = res[rows[1][0]]['hd2'], res[rows[2][0]]['hd2']
pa, pb = 10 ** (a / 10), 10 ** (b / 10)
P('HD2 power attributable to the top-of-range error (A - B): %.1f %% of the static-replay HD2 (A %.1f dBc, B %.1f dBc); the simulated chain HD2 is %.1f dBc' % (100 * max(0.0, 1 - pb / pa), a, b, res[rows[0][0]]['hd2']))
open(os.path.join(OUT, 'hd2_split_%s.log' % ck), 'w').write('\n'.join(L) + '\n')
