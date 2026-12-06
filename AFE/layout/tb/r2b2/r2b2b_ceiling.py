#!/usr/bin/env python3
"""R2B2 step 1 / 2: the SCHEMATIC amplifier alone (electrode Randles network -> routing TGATE (closed) -> afe_chc, real bias_genc, 20 fF load), sine from the DC operating point for
tstop seconds (the R2A 4.1c method of AFE/layout/tb/r2a/r2a_amp_settle.py, same netlist pieces from x2lib), then the settled output DC level and its shift against the no-signal level.
Differences from r2a_amp_settle.py: schematic, not the extracted amp_ch; the pseudo-resistor convention is selectable; design files can be replaced by candidate copies (step 2).
  conv     : design   = AFE/amp/spice/pseudoR.spice as is (pseudo-resistor devices WITHOUT junction area, the lptb 'design' convention)
             junction = the six pseudo-resistor devices WITH junction area / perimeter (lptb.pseudo_r_with_diffusion, the lptb --junction convention): the full device model
  env R2B2_SUBST = 'base=file[,base=file...]': replaces '.include AFE/amp/spice/<base>.spice' by '.include <file>' (candidate netlists, step 2; the design files are not touched)
  env R2B2_TAG   = name suffix of the candidate (default 'base')
  env R2B2_TMAX  = transient max step (default 20u, as R2A; the 200 s runs use 40u, checked against 20u at 20 s)
  env R2A_APK    = amplitude at the amplifier output in V pk (default 0.45); electrode amplitude = APK / g, g = the schematic gain at f (baseline/amp_ac.json is the 1 kHz-ish mid-band; we use
                   g_mid_db - the measured amplitude is printed, so the actual output amplitude is reported, not assumed)
  mode     : sine | dc
usage: r2b2_amp_settle.py <ck> <tstop_s> <design|junction> <sine|dc> [M=3] [N=128]  -> AFE/layout/sim/r2b2/settle_<tag>_<conv>_<ck>_<mode>[_<mV>mV].log (+ .json), waveform $AFE_SCRATCH/r2b2/*.npz"""
import os, sys, time, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); TB = os.path.dirname(H)
sys.path.insert(0, TB); sys.path.insert(0, os.path.join(TB, 'r2a'))
import lptb
OUT = os.path.join(lptb.LAY, 'sim', 'r2b2'); BIG = os.path.join(os.environ.get('AFE_SCRATCH', '/tmp/rev2_scratch'), 'r2b2')
os.makedirs(OUT, exist_ok=True); os.makedirs(BIG, exist_ok=True)
lptb.amp_x2_env('schematic', None)                                  # schematic amplifier: the X2_AMP_* variables are removed
sys.path.insert(0, os.path.join(lptb.ADC, 'scripts'))
import x2lib as X
X.NPAR = 2
_cr = X.check_resources
X.check_resources = lambda min_gb=1.5, min_mb=1200: _cr(1.5, min_mb)   # rev2 override 3: stop below 1.5 GB free on /foss/designs

ck, tstop, conv, mode = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4]
M = int(sys.argv[5]) if len(sys.argv) > 5 else 3; N = int(sys.argv[6]) if len(sys.argv) > 6 else 128
assert conv in ('design', 'junction') and mode in ('sine', 'dc')
tag = os.environ.get('R2B2_TAG', 'base'); APK = float(os.environ.get('R2A_APK', '0.45'))
subst = dict(kv.split('=', 1) for kv in os.environ.get('R2B2_SUBST', '').split(',') if kv)
vdd = X.COR[ck][2]; f = M * 4000.0 / N
gdb = json.load(open(os.path.join(lptb.LAY, 'baseline', 'amp_ac.json')))['corners'][ck]['values']['g_mid_db']
ae = APK / 10 ** (gdb / 20) if mode == 'sine' else 0.0
name = 'ceil_%s_%s_%s_%s' % (tag, conv, ck, mode) + ('_%dmV' % round(APK * 1e3) if mode == 'sine' else '') + ('_%gs' % tstop if tstop > 25 else '') + ('_tmax%s' % os.environ['R2B2_TMAX'] if os.environ.get('R2B2_TMAX') and tstop <= 25 else '')
out = []; t00 = time.time()
def P(s): print(s, flush=True); out.append(s)

def prdiff_all():
    """junction convention: lptb.pseudo_r_with_diffusion (junction area on pseudo_r_fg, pseudo_r_bs and pseudo_r) of the pseudoR file in use (R2B2_SUBST pseudoR= or the design file)"""
    lptb.AMP_SUBST.clear(); lptb.AMP_SUBST.update({k: v for k, v in subst.items() if k == 'pseudoR'})
    return lptb.pseudo_r_with_diffusion()
L = X.header(ck, 'R2B2 schematic amplifier alone, long run (%s, %s, %s)' % (tag, conv, mode), amp=True, gmin='1e-16')
def inc(ln):
    if conv == 'junction' and ln.strip() == '.include %s/spice/pseudoR.spice' % X.AMP: return '.include ' + prdiff_all()
    for b, fn in subst.items():
        if ln.strip() == '.include %s/spice/%s.spice' % (X.AMP, b): return '.include %s' % os.path.abspath(fn)
    return ln
L = [inc(l) for l in L]
for b, fn in subst.items():
    if not (b == 'pseudoR' and conv == 'junction') and not any(l.strip() == '.include %s' % os.path.abspath(fn) for l in L): sys.exit('R2B2_SUBST %s: no include line of %s.spice in the header' % (b, b))
sl = ['Vsin0 esa0 tis SIN(0 %.9e %.9g 0 0 0)' % (ae, f), 'Vstp0 es0 esa0 0']
L += ['.include %s' % os.path.abspath(X.AFE + '/../TGATE/TGATE.spice')] + X.supply(vdd) + X.ref_electrode() + X.bias() + X.amp_channel(0, sl, tgate=True) + ['Cl out0 vssi 20f']
PR = {'vn2': 'xch0.xs2.vn2', 'v1': 'xch0.v1', 'vn': 'xch0.xs1.vn', 'gm2': 'xch0.gm2', 'o2': 'xch0.xs2.xota2.o2', 'vg2': 'vg2', 'vcmo': 'vcmo'}
PR.update(dict(kv.split('=', 1) for kv in os.environ.get('R2B2_PROBES', '').split(',') if kv))      # candidate-specific nodes, e.g. mid=xch0.xs2.xr.x
DEV = {'m4': 'xch0.xs2.xota2.xm4', 'm2': 'xch0.xs2.xota2.xm2', 'mt': 'xch0.xs2.xota2.xmt', 'mf': 'xch0.xs2.xota2.xmf', 'ms': 'xch0.xs2.xota2.xms', 'm3': 'xch0.xs2.xota2.xm3', 'm1': 'xch0.xs2.xota2.xm1'}   # R2B2b: OTA-2 devices
SV = ['@m.%s.m0[%s]' % (p, q) for p in DEV.values() for q in ('vdsat', 'vds', 'vgs', 'id')]
L += X.tail(['v(out0)', 'v(rec0)'] + ['v(%s)' % n for n in PR.values()] + SV, tstop, os.environ.get('R2B2_TMAX', '20u'), tstep='1m')
P('# R2B2 %s %s %s: schematic amplifier alone (TGATE in), from the DC operating point, pseudo-R convention %s, %s, tstop %.3f s' % (name, X.COR[ck], time.strftime('%Y-%m-%d %H:%M'), conv,
  'electrode sine %.2f uV pk, %.4f Hz (target %.0f mV pk at the output, g_mid %.3f dB)' % (ae * 1e6, f, APK * 1e3, gdb) if mode == 'sine' else 'no signal', tstop))
P('# replaced files: ' + (', '.join('%s -> %s' % kv for kv in subst.items()) or 'none') + ('; pseudoR (junction convention) -> %s' % prdiff_all() if conv == 'junction' else ''))
r = X.run_jobs([('a', '\n'.join(L) + '\n')], tag='r2b2_%s_%s' % (ck, mode), wall=5400.0)['a']
if not r['ok']:
    P('FAILED %s' % r['tail']); open(os.path.join(OUT, name + '.log'), 'w').write('\n'.join(out) + '\n'); sys.exit(1)
w = X.Wave(r['raw']); ts = np.arange(1e-3, tstop, 250e-6); y = w.at('v(out0)', ts)
np.savez(os.path.join(BIG, name + '.npz'), t=ts, out=y, f=f, ae=ae, **{k: w.at('v(%s)' % n, ts) for k, n in PR.items()})
res = {'ck': ck, 'conv': conv, 'tag': tag, 'mode': mode, 'apk_target': APK, 'ae_uV': ae * 1e6, 'f': f, 'tstop': tstop, 'subst': subst}
for lab, (a_, b_) in (('start', (0.001, 0.005)), ('end', (tstop - N * 250e-6, tstop))):
    m = (ts >= a_) & (ts < b_)
    if lab == 'end' and ae > 0:
        Am = np.c_[np.cos(2 * np.pi * f * ts[m]), np.sin(2 * np.pi * f * ts[m]), np.ones(m.sum())]; c, *_ = np.linalg.lstsq(Am, y[m], rcond=None)
        res.update(out_mean=float(y[m].mean()), out_pk=float(np.hypot(c[0], c[1])), out_max=float(y[m].max()), out_min=float(y[m].min()))
    elif lab == 'end':
        res.update(out_mean=float(y[m].mean()), out_pk=0.0, out_max=float(y[m].max()), out_min=float(y[m].min()))
    res['nodes_' + lab] = {k: float(w.at('v(%s)' % n, ts[m]).mean()) for k, n in PR.items()}
    P('node means, %s (%.3f-%.3f s): out %.5f V (p-p %.1f mV)' % (lab, a_, b_, y[m].mean(), 1e3 * np.ptp(y[m])) + ''.join(', %s %.5f V (p-p %.1f mV)' % (k, w.at('v(%s)' % n, ts[m]).mean(), 1e3 * np.ptp(w.at('v(%s)' % n, ts[m]))) for k, n in PR.items()))
P('settled (last %d ms): out mean %.5f V, sine %.1f mV pk, max %.4f V, min %.4f V' % (round(N * 0.25), res['out_mean'], res['out_pk'] * 1e3, res['out_max'], res['out_min']))
dcf = os.path.join(OUT, 'settle_%s_%s_%s_dc.json' % (tag, conv, ck))
if mode == 'sine' and os.path.exists(dcf):
    d0 = json.load(open(dcf)); res['shift_mV'] = 1e3 * (res['out_mean'] - d0['out_mean'])
    P('DC SHIFT vs the no-signal run (%s, out %.5f V): %+.1f mV' % (os.path.basename(dcf), d0['out_mean'], res['shift_mV']))
elif mode == 'sine':
    res['shift_mV'] = 1e3 * (res['out_mean'] - res['nodes_start']['vcmo']) if False else None
    P('DC SHIFT: no-signal run %s missing; out mean - vcmo = %+.1f mV (reference only)' % (os.path.basename(dcf), 1e3 * (res['out_mean'] - res['nodes_end']['vcmo'])))
rec = N
for t0 in sorted(set([q for q in (0.005, 0.02, 0.1, 0.3, 0.5, 1.0, 2.0, 3.0, 5.0, 8.0, 10.0, 12.0, 15.0, 18.0, 20.0, 30.0, 40.0, 50.0, 60.0, 80.0, 100.0, 120.0, 150.0, 180.0) if q < tstop - N * 250e-6] + [tstop - N * 250e-6])):
    m = (ts >= t0) & (ts < t0 + N * 250e-6)
    if m.sum() < N * 0.9: continue
    tt = ts[m] - t0; Am = np.c_[np.cos(2 * np.pi * f * ts[m]), np.sin(2 * np.pi * f * ts[m]), np.ones(m.sum()), tt, tt * tt] if ae > 0 else np.c_[np.ones(m.sum()), tt, tt * tt]
    c, *_ = np.linalg.lstsq(Am, y[m], rcond=None); sl_ = Am[:, -3:] @ c[-3:]
    P('record from %.3f s: mean %.5f V, slow component p-p %.3f mV = %.2f LSB, slope %+.5f V/s%s' % (t0, y[m].mean(), np.ptp(sl_) * 1e3, np.ptp(sl_) / (vdd / 4096), c[-2],
      ', sine %.2f mV pk' % (1e3 * np.hypot(c[0], c[1])) if ae > 0 else ''))
    res['slope_end_V_s'] = float(c[-2])
P('wall %.0f s (ngspice %.0f s)' % (time.time() - t00, r['wall']))
# R2B2b: the positive / negative peak of the last two periods at 20 us resolution: node voltages, Vds / Vdsat / Vgs / Id of the OTA-2 devices
tt = np.arange(tstop - 2.0 / f, tstop - 1e-5, 20e-6); yy = w.at('v(out0)', tt); PK = {}
for lab, i in (('top', int(np.argmax(yy))), ('bottom', int(np.argmin(yy))), ('mid', int(np.argmin(abs(yy - yy.mean()))))):
    t0 = tt[i]; PK[lab] = {'t': float(t0), 'out': float(yy[i])}
    for k, n_ in PR.items(): PK[lab][k] = float(w.at('v(%s)' % n_, [t0])[0])
    for d_, p_ in DEV.items():
        for q_ in ('vdsat', 'vds', 'vgs', 'id'):
            try: PK[lab]['%s.%s' % (d_, q_)] = float(w.at('v(@m.%s.m0[%s])' % (p_, q_), [t0])[0])
            except Exception as e: PK[lab]['%s.%s' % (d_, q_)] = None
for lab in PK:
    Pm = PK[lab]
    P(('peak %-6s out %.4f V, ' % (lab, Pm['out'])) + ', '.join('%s %.4f' % (k, v) for k, v in Pm.items() if k not in ('t', 'out') and '.' not in k and v is not None))
    for d_ in DEV:
        g_ = lambda q: Pm.get(d_ + '.' + q)
        if g_('vds') is not None and g_('vdsat') is not None:
            P('   %-3s |vds| %.4f |vdsat| %.4f margin %+.4f V  |vgs| %s  id %s' % (d_, abs(g_('vds')), abs(g_('vdsat')), abs(g_('vds')) - abs(g_('vdsat')),
              '%.4f' % abs(g_('vgs')) if g_('vgs') is not None else 'n/a', '%.3e' % g_('id') if g_('id') is not None else 'n/a'))
        else:
            P('   %-3s saves missing: %s' % (d_, {q: g_(q) for q in ('vdsat', 'vds', 'vgs', 'id')}))
res['peaks'] = PK
json.dump(res, open(os.path.join(OUT, name + '.json'), 'w'), indent=1)
open(os.path.join(OUT, name + '.log'), 'w').write('\n'.join(out) + '\n')
