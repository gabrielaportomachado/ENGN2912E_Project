#!/usr/bin/env python3
"""R2B3 step 4: where does the bit-10 trial (code 1024) get its extra threshold shift?  SCHEMATIC ADC alone (design cells of AFE/adc/spice: K2 drivers + trimmed DAC), typ, closed-loop replay
of x2lib, a handful of inputs just below / above the 1024 boundary, extra waveforms saved: plate t, reference ci, bottoms b10 / b11 / b9, m, the comparator inputs.
usage: r2b3_probe.py <typ|ff85|ss-40> <B> [q,q,...]   -> prints, per conversion and trial, x, decision and node levels at the clock; log in AFE/layout/sim/r2b3/probe_<ck>_<B>.log"""
import os, sys, time, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'r2a'))
os.environ.setdefault('R2A_ADC', 'schematic')
import r2a_lin as RL
X, S = RL.X, RL.S
ck, B = sys.argv[1], int(sys.argv[2]); qs = [float(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else [-1.5, -0.5, 0.5, 1.5]
EXTRA = [v for v in os.environ.get('PROBE_NODES', 'v(xs0.b10) v(xs0.b11) v(xs0.b9) v(m0)').split()]
_tail = X.tail
X.tail = lambda saves, tstop, tmax, tstep='1n', extra_ctl=(): _tail(list(saves) + EXTRA, tstop, tmax, '20p' if tstep == '20p' else tstep, extra_ctl)
vdd = X.COR[ck][2]; lsb = vdd / 4096
OUT = os.path.join(H, '..', '..', 'sim', 'r2b3'); os.makedirs(OUT, exist_ok=True); logf = os.path.join(OUT, 'probe_%s_%d.log' % (ck, B)); open(logf, 'w').close()
def P(s): print(s, flush=True); open(logf, 'a').write(s + '\n')
cal = X.Cal(vdd); cal.theta = -27.0 * lsb
v0 = [(c + 0.37) * lsb for c in (700.3, 1300.6, 2300.2, 3300.8)]
r0 = RL.run_set(ck, v0, 'pr0', cal, P); ok = r0[:, 1] >= 0
off = float(np.median(r0[ok, 0] / lsb - r0[ok, 1] - 0.5)); P('code offset %+.2f LSB' % -off)
# the staircase
vins = [(B + off + q + 0.5) * lsb for q in qs]; v = [vins[0]] + vins
tcs = [20e-9 + k * S.TFR for k in range(len(v))]
e = X.Exp('prb', ck, 1, tcs, S.T, S.builder(ck, v, tcs), [v], cal, resume_last=False)
X.closed_loop([e], log=P, tag='prb', maxpass=14, wall=5400.0, keep_wave=True)
if e.failed: P('FAILED ' + str(e.failed)); sys.exit(1)
w, m = e.wave, e.meta
get = lambda n: w.v(n)
names = ['v(t0)', 'v(ci0)'] + EXTRA
def at(n, t): return float(np.interp(t, w.t, get(n)))
c = e.codes()[0]
for f in range(1, len(v)):
    P('--- conversion %d: vin %.4f V (= B %+.2f LSB), code %d, bits %s' % (f, v[f], qs[f - 1], c[f], ''.join(map(str, e.bits[0][f]))))
    for k in range(1, 13):
        tc = m['tck'][0, f, k - 1]; tcap = m['tcap'][0, f, k - 1]
        P('  trial %2d x %+8.2f LSB dec %d | ' % (k, e.x[0, f, k - 1] / lsb, e.dec[0, f, k - 1]) + ' '.join('%s %.4f' % (n[2:-1], at(n, tc - 0.1e-9)) for n in names) +
          ' | t slope@clk %.2f mV/ns' % ((at('v(t0)', tc - 0.1e-9) - at('v(t0)', tc - 2.1e-9)) / 2.0 * 1e3) + ' | t(-20ns) %.4f' % at('v(t0)', tc - 20e-9))
        if k >= int(os.environ.get("PROBE_K", "4")): break
