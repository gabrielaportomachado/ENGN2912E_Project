#!/usr/bin/env python3
"""R2A addition (item 1b settling): the AMPLIFIER ALONE of the chain (electrode Randles network -> routing TGATE -> extracted amp_ch, lptb.amp_x2_env convention, real bias_genc, 20 fF load),
started from the DC operating point exactly as r2a_chain.py, run for a long time: where does the slow drift of the output come from and when is it gone?
  mode sine : the chain's electrode sine (450 mV pk at the output, f = M * 4000 / N) from t = 0
  mode dc   : no signal (electrode at the tissue level): the drift of the DC operating point itself
  mode rst  : no signal, RST_AMP (fs) held high for the first TRST, then released: the reset transient
Prints the slow component (output sampled at 4 kS/s, sine removed by a least-squares fit over sliding 32 ms records) and the drift rate vs time.
Optional R2A_APK = amplitude at the amplifier output / ADC input in V pk (default 0.45; the electrode amplitude is R2A_APK / the as-built gain of top_e2e.json); with R2A_APK set the names get
_<mV>mV.  The internal nodes of the extracted amplifier are saved too (lptb ANCHORS: vn / vp = stage-1 inputs after Cin, v1 = stage-1 output, vn2 = stage-2 input after its coupling cap,
o1 / o2 = OTA outputs): mean of every node at the start and over the last record, to locate the stage that shifts.
usage: r2a_amp_settle.py <ck> <tstop_s> <sine|dc|rst> [M=3] [N=128] [TRST_ms=1]   -> sim/r2a/amp_settle_<ck>_<mode>[_<mV>mV].log, waveform $AFE_SCRATCH/r2a/amp_settle_<ck>_<mode>[_<mV>mV].npz"""
import os, sys, time, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2alib as R
lptb = R.lptb
X, A, D = R.x2()
ck, tstop, mode = sys.argv[1], float(sys.argv[2]), sys.argv[3]
M = int(sys.argv[4]) if len(sys.argv) > 4 else 3; N = int(sys.argv[5]) if len(sys.argv) > 5 else 128; trst = float(sys.argv[6]) * 1e-3 if len(sys.argv) > 6 else 1e-3
vdd = X.COR[ck][2]; f = M * 4000.0 / N; out = []; t00 = time.time(); APK = float(os.environ.get('R2A_APK', '0.45'))
name = 'amp_settle_%s_%s' % (ck, mode) + ('_%dmV' % round(APK * 1e3) if 'R2A_APK' in os.environ else '')
def P(s): print(s, flush=True); out.append(s)
while True:
    sl_ = X._slot_take()
    if sl_: break
    time.sleep(5)
try:
    dut = lptb.amp_x2_env(R.PEX_AMP, ck, P)
finally:
    X._slot_free(sl_)
X.AMP_INC = [os.path.abspath(q) for q in os.environ['X2_AMP_INC'].split(':') if q]; X.AMP_SUB = os.environ['X2_AMP_SUBCKT']; X.AMP_NS = open(os.environ['X2_AMP_NODESET']).read().split('\n')
g = 10 ** (json.load(open(os.path.join(lptb.POST, 'top_e2e.json')))['corners'][ck]['values']['gain_sine_code_db'] / 20); ae = APK / g if mode == 'sine' else 0.0
PR = {k: 'xch0.xpex.' + v for k, v in dut.probes.items() if k in ('vn', 'vp', 'v1', 'vn2', 'o1', 'o2')}
sl = ['Vsin0 esa0 tis SIN(0 %.9e %.9g 0 0 0)' % (ae, f), 'Vstp0 es0 esa0 0']
L = X.header(ck, 'R2A amplifier alone, long run (%s)' % mode, amp=True, gmin='1e-16') + ['.include %s' % os.path.abspath(X.AFE + '/../TGATE/TGATE.spice')] + X.supply(vdd) + X.ref_electrode() + X.bias() + X.amp_channel(0, sl, tgate=True) + ['Cl out0 vssi 20f']
if mode == 'rst':
    L = [l.replace('Vfs0 fs0 vssi 0', 'Vfs0 fs0 vssi PWL(0 %.4g %.6e %.4g %.6e 0)' % (vdd, trst, vdd, trst + 1e-6)) for l in L]
L += X.tail(['v(out0)', 'v(rec0)'] + ['v(%s)' % n for n in PR.values()], tstop, '20u', tstep='1m')
P('# R2A %s %s %s: amplifier alone (TGATE in), from the DC operating point, %s, tstop %.3f s%s' % (name, X.COR[ck], time.strftime('%Y-%m-%d %H:%M'),
  'electrode sine %.2f uV pk, %.4f Hz' % (ae * 1e6, f) if mode == 'sine' else 'no signal', tstop, ', RST_AMP high until %.3g ms' % (trst * 1e3) if mode == 'rst' else ''))
r = X.run_jobs([('a', '\n'.join(L) + '\n')], tag='r2s_%s_%s' % (ck, mode), wall=5400.0)['a']
if not r['ok']: P('FAILED %s' % r['tail']); open(os.path.join(R.OUT, name + '.log'), 'w').write('\n'.join(out) + '\n'); sys.exit(1)
w = X.Wave(r['raw']); ts = np.arange(1e-3, tstop, 250e-6); y = w.at('v(out0)', ts); yr = w.at('v(rec0)', ts)
np.savez(os.path.join(R.BIG, name + '.npz'), t=ts, out=y, rec=yr, f=f, ae=ae, **{k: w.at('v(%s)' % n, ts) for k, n in PR.items()})
P('internal nodes (lptb ANCHORS of the extracted amp_ch): ' + ', '.join('%s = %s' % kv for kv in PR.items()))
P('amplitude at the output: target %.0f mV pk (electrode %.2f uV pk)' % (APK * 1e3, ae * 1e6))
for lab, (a_, b_) in (('start (0.001-0.005 s)', (0.001, 0.005)), ('end (last %d ms)' % round(N * 0.25), (tstop - N * 250e-6, tstop))):
    m = (ts >= a_) & (ts < b_)
    P('node means, %s: out %.5f V (sine %.1f mV pk)' % (lab, y[m].mean(), 1e3 * np.ptp(y[m]) / 2) + ''.join(', %s %.5f V (p-p %.1f mV)' % (k, w.at('v(%s)' % n, ts[m]).mean(), 1e3 * np.ptp(w.at('v(%s)' % n, ts[m]))) for k, n in PR.items()))
P('wall %.0f s (ngspice %.0f s)' % (time.time() - t00, r['wall']))
rec = int(round(N / M * 0 + N))                                    # record length = N samples (32 ms at N = 128)
for t0 in [0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 15.0, 19.9]:
    m = (ts >= t0) & (ts < t0 + N * 250e-6)
    if m.sum() < N * 0.9: continue
    tt = ts[m] - t0; Am = np.c_[np.cos(2 * np.pi * f * ts[m]), np.sin(2 * np.pi * f * ts[m]), np.ones(m.sum()), tt, tt * tt] if ae > 0 else np.c_[np.ones(m.sum()), tt, tt * tt]
    c, *_ = np.linalg.lstsq(Am, y[m], rcond=None); sl_ = Am[:, -3:] @ c[-3:]
    P('record from %.3f s (%d samples): mean %.5f V, slow component p-p %.3f mV = %.2f LSB, slope at the start %+.4f V/s%s' % (t0, m.sum(), y[m].mean(), np.ptp(sl_) * 1e3, np.ptp(sl_) / (vdd / 4096), c[-2],
      ', sine %.2f mV pk' % (1e3 * np.hypot(c[0], c[1])) if ae > 0 else ''))
open(os.path.join(R.OUT, name + '.log'), 'w').write('\n'.join(out) + '\n')
