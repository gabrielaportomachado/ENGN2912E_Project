"""R2A: ADC ALONE on the extracted adc_ch, MANY conversions in ONE transient (closed-loop PWL replay of x2lib, frames of 250 us = 4 kS/s, SCLK 2 MHz, D3 / STA timing of the corner).
The ideal input source is a staircase: frame f converts vin[f]; the source moves to vin[f] 125 us before frame f (half-way through the tracking phase of frame f-1, the TG is on), with a 1 us ramp.
Frame 0 is a dummy conversion from the DC operating point at vin[0] (the host discards the first conversion, Decision 43d) and is not returned.
stair(ck, vins, tag) -> (codes, T, x12, cal, exp)     T = sub-LSB level of the transition tested at trial 12 minus its ideal value (x2_adc.trans_err)."""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2alib as R
X, A, D = R.x2()
TFR = 250e-6; T = 500e-9
def builder(ck, vins, tcs, tmax='1u'):
    vdd = X.COR[ck][2]
    pts = [(0.0, vins[0])]
    for f in range(1, len(vins)):
        ts = tcs[f] - 125e-6
        pts += [(ts, vins[f - 1]), (ts + 1e-6, vins[f])]
    src = 'Vin0 vin0 vssi PWL(' + ' '.join('%.9e %.9g' % p for p in pts) + ')'
    def build(lines, meta):
        L = X.header(ck, 'R2A ADC alone staircase', amp=False, gmin='1e-16') + X.supply(vdd) + [src] + X.adc_cell(0, 'vin0', ref=os.environ.get('R2B_REF', 'cref')) + lines   # R2B_REF (R2B diagnostic): ideal / tied; default cref = the design
        L += X.tail(['v(t0)', 'v(ci0)', 'v(cq0)', 'v(cqn0)'], meta['tcap'].max() + 3e-9, tmax, tstep='20p')
        return '\n'.join(L) + '\n'
    return build
def stair(ck, vins, tag, cal=None, log=print, maxpass=14, wall=5400.0):
    vins = [vins[0]] + list(vins)
    tcs = [20e-9 + k * TFR for k in range(len(vins))]
    cal = cal or X.Cal(X.COR[ck][2])
    e = X.Exp(tag, ck, 1, tcs, T, builder(ck, vins, tcs), [vins], cal, resume_last=False)
    X.closed_loop([e], log=log, tag=tag, maxpass=maxpass, wall=wall, keep_wave=False)
    if e.failed: return None, None, None, cal, e
    c = e.codes()[0][1:]; x12 = e.x[0, 1:, 11]
    t = np.array([A.trans_err(cal, v, x, int(cc)) for v, x, cc in zip(vins[1:], x12, c)])
    return c, t, x12, cal, e
if __name__ == '__main__':
    import time
    ck = sys.argv[1]; n = int(sys.argv[2]); t0 = time.time()
    v = list(1.20 + np.arange(n) * 0.0293)
    c, t, x, cal, e = stair(ck, v, 'r2bstair')
    print('codes', c, 'passes', e.npass, 'fix', e.nfix, 'WALL', time.time() - t0, 'per conv', (time.time() - t0) / n)
