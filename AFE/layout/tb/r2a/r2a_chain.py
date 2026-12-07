#!/usr/bin/env python3
"""R2A item 1(b): ENOB of the CHAIN electrode -> code, one channel, transistor level, extracted amp_ch (AFE/layout/sim/flow/amp_ch.pex.spice, design convention of lptb.amp_x2_env:
pseudo-resistor junction area stripped, node guesses of a power-up run) + routing TGATE (record, closed) + extracted adc_ch (lptb.adc_env), real bias_genc, ideal 3.3 V supply.
Method = X2 S3 (AFE/adc/scripts/x2_s3.py) / top_e2e (x2_s1 builder with the TGATE): electrode sine from its zero crossing at t = 0, TPRE 5 ms, then N + 1 frames at 4 kS/s (frame 0 discarded),
SCLK 2 MHz, closed-loop PWL replay; the electrode amplitude is set so that the ADC input is 450 mV pk with the as-built end-to-end gain of L3b (sim/post/top_e2e.json gain_sine_code_db).
Amplifier noise is NOT in a transient run: it is added ANALYTICALLY as in X2 S3 (white, output-referred rms VN = the X2 S3 / D5 value x the post-layout / pre-layout ratio of the amplifier input
noise of tb_amp_noise.py, sim/post/amp_noise.json vs baseline/amp_noise.json).  ENOB raw and FS-referred as r2a_enob.py.
SETTLED variant (user request 2026-12-05; 4th argument = TS in units of the high-pass time constant tau_lo = 1 / (2 pi f_lo), f_lo of sim/post/amp_ac.json): the amplifier ALONE (same netlist
part: electrode, TGATE, bias, extracted amp_ch, 20 fF) first runs from the DC operating point with the electrode sine ON for TS = n tau_lo; ALL node voltages are saved around TS (.save all, .tran tstart = TS - 1 ms; ngspice
`wrnodev` skips the nodes inside the extracted amplifier) and the chain run starts from the state at the time point nearest TS (.ic, held during the operating point and then released; the SIN phase continued, local t = 0 = global TS; the amplifier node guesses are not used).
The record then starts TPRE = 1 ms after that (TG / ADC start), so the amplifier has been driven for TS + 1 ms.  Names get the suffix _settled.
usage: r2a_chain.py <typ|ff85|ss-40> [N=256] [M=3] [TS: in units of tau_lo, or in seconds with a trailing s (e.g. 20s); 0 = not settled]   -> sim/r2a/chain_<ck>_N<N>[_settled].log, summary in sim/r2a/enob_summary.log"""
import os, sys, time, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2alib as R
lptb = R.lptb
X, A, D = R.x2()
sys.path.insert(0, os.path.join(lptb.ADC, 'scripts'))
import x2_s1 as S1
from r2a_enob import spectrum, enob_lines
T = 500e-9; TFR = 250e-6
VN_S3 = {'typ': 1.83e-3, 'ff85': 2.06e-3, 'ss-40': 1.64e-3}          # X2 S3 / D5 / A4c NOISE_D output noise rms (schematic; ESTIMATE)
if __name__ == '__main__':
    ck = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 256; M = int(sys.argv[3]) if len(sys.argv) > 3 else 3; a4 = sys.argv[4] if len(sys.argv) > 4 else '0'; nts = float(a4.rstrip('s')) if len(sys.argv) > 4 else 0.0
    vdd = X.COR[ck][2]; lsb = vdd / 4096; f = M * 4000.0 / N; tpre = 1e-3 if nts > 0 else 5e-3; t00 = time.time(); out = []
    name = 'chain_%s_N%d' % (ck, N) + ('_settled' if nts > 0 else '') + ('_%dmV' % round(float(os.environ['R2C_APK']) * 1e3) if os.environ.get('R2C_APK') else ''); logf = os.path.join(R.OUT, name + '.log')
    def P(s): print(s, flush=True); out.append(s)
    # amplifier PEX environment; its power-up run holds one x2 slot (<= 2 ngspice machine-wide)
    while True:
        sl_ = X._slot_take()
        if sl_: break
        time.sleep(5)
    try:
        lptb.amp_x2_env(R.PEX_AMP, ck, P)
    finally:
        X._slot_free(sl_)
    X.AMP_INC = [os.path.abspath(q) for q in os.environ['X2_AMP_INC'].split(':') if q]; X.AMP_SUB = os.environ['X2_AMP_SUBCKT']; X.AMP_NS = open(os.environ['X2_AMP_NODESET']).read().split('\n')
    post = json.load(open(os.path.join(lptb.POST, 'amp_noise.json')))['corners'][ck]['values']['noise_real_uv']; pre = json.load(open(os.path.join(lptb.BASE, 'amp_noise.json')))['corners'][ck]['values']['noise_real_uv']
    vn = VN_S3[ck] * post / pre
    APK = float(os.environ.get('R2C_APK', '0.45'))      # R2C: amplitude at the ADC input [V pk] (default 0.45; 0.24 -> names get _240mV); R2C_E2E = top_e2e.json of the run whose as-built gain is used (default: sim/post, L3b)
    g = 10 ** (json.load(open(os.environ.get('R2C_E2E') or os.path.join(lptb.POST, 'top_e2e.json')))['corners'][ck]['values']['gain_sine_code_db'] / 20); ae = APK / g
    P('# R2A %s %s %s: CHAIN electrode -> TGATE -> extracted amp_ch %s -> extracted adc_ch %s; electrode sine %.2f uV pk (%.0f mV pk at the ADC input / as-built gain %.1f V/V), %.4f Hz (M = %d of N = %d), TPRE 5 ms, '
      'SCLK 2 MHz, tmax %s, abstol 1e-12 | amplifier noise analytic: %.3f mV rms at the output (X2 S3 %.2f mV x post/pre %.4f)' %
      (name, X.COR[ck], time.strftime('%Y-%m-%d %H:%M'), os.path.relpath(R.PEX_AMP, lptb.REPO), os.path.relpath(R.PEX_ADC, lptb.REPO), ae * 1e6, APK * 1e3, g, f, M, N, S1.TMAX, vn * 1e3, VN_S3[ck] * 1e3, post / pre))
    cal = X.Cal(vdd); P('predictor ' + R.seed_cal(X, ck, cal))
    tcs = [tpre + k * TFR for k in range(N + 1)]; sl = ['Vsin0 esa0 tis SIN(0 %.9e %.9g 0 0 0)' % (ae, f), 'Vstp0 es0 esa0 0']; ic = []
    TGI = ['.include %s' % os.path.abspath(X.AFE + '/../TGATE/TGATE.spice')]
    if nts > 0:
        flo = json.load(open(os.path.join(lptb.POST, 'amp_ac.json')))['corners'][ck]['values']['f_lo_hz']; tau = 1 / (2 * np.pi * flo); ts = nts if a4.endswith('s') else nts * tau; nts = ts / tau
        # settling run: the amplifier alone with the sine on until ts + 10 ms; ALL node voltages saved from ts - 1 ms only (.tran tstart)
        Ls = X.header(ck, 'R2A chain: amplifier alone, settling with the sine on', amp=True, gmin='1e-16') + TGI + X.supply(vdd) + X.ref_electrode() + X.bias() + X.amp_channel(0, sl, tgate=True) + ['Cl out0 vssi 20f']
        Ls += ['.save all', '.tran 1m %.9e %.9e 20u' % (ts + 10e-3, ts - 1e-3), '.control', 'set filetype=binary', 'run', 'write @RAW@', 'quit', '.endc', '.end']
        r = X.run_jobs([('set', '\n'.join(Ls) + '\n')], tag='r2c_set_%s' % ck, wall=5400.0)['set']
        if not r['ok']:
            P('RESULT %s: settling run FAILED %s' % (name, r['tail'])); open(logf, 'w').write('\n'.join(out) + '\n'); sys.exit(1)
        w0 = X.Wave(r['raw']); k = int(np.argmin(np.abs(w0.t - ts))); tst = float(w0.t[k])
        ic = ['.ic v(%s)=%.12g' % (nm[2:-1] if nm.startswith('v(') else nm, w0.a[k, q]) for q, nm in enumerate(w0.names)
              if q > 0 and '#branch' not in nm and not nm.startswith('i(') and '[' not in nm and nm not in ('time',)]
        ref_t = w0.t[k:]; ref_v = w0.v('v(out0)' if 'v(out0)' in w0.names else 'out0')[k:]
        P('settling: f_lo %.4f Hz (sim/post/amp_ac.json) -> tau_lo %.3f s; amplifier alone with the sine on for TS = %.1f tau_lo = %.3f s (ngspice %.0f s); state at t = %.6f s: %d node voltages -> .ic (held during the operating point, then released); SIN phase continued' %
          (flo, tau, nts, ts, r['wall'], tst, len(ic)))
        ph = (360.0 * f * tst) % 360.0; sl = ['Vsin0 esa0 tis SIN(0 %.9e %.9g 0 0 %.9f)' % (ae, f, ph), 'Vstp0 es0 esa0 0']; X.AMP_NS = []
    L = X.header(ck, 'R2A chain: amplifier alone (first-pass prediction)', amp=True, gmin='1e-16') + TGI + X.supply(vdd) + X.ref_electrode() + X.bias() + X.amp_channel(0, sl, tgate=True) + ['Cl out0 vssi 20f'] + ic + X.tail(['v(out0)'], tcs[-1] + 1e-6, '2u', tstep='1u')
    r = X.run_jobs([('amp', '\n'.join(L) + '\n')], tag='r2c_amp_%s' % ck, wall=5400.0)['amp']
    if not r['ok']:
        P('RESULT %s: amplifier-only run FAILED %s' % (name, r['tail'])); open(logf, 'w').write('\n'.join(out) + '\n'); sys.exit(1)
    vu = X.Wave(r['raw']).at('v(out0)', np.array(tcs)); P('amplifier alone: output at the %d sampling instants %.4f..%.4f V, wall %.0f s' % (N + 1, vu.min(), vu.max(), r['wall']))
    if nts > 0:
        wa = X.Wave(r['raw']); tq = np.arange(0.0, 9.5e-3, 50e-6); d = wa.at('v(out0)', tq) - np.interp(tq + tst, ref_t, ref_v)
        P('handoff check: amplifier alone restarted from the .ic state vs the settling run continued, first 9.5 ms: max |difference| %.3f mV = %.3f LSB (at %.2f ms)' % (np.abs(d).max() * 1e3, np.abs(d).max() / lsb, tq[np.argmax(np.abs(d))] * 1e3))
        tw = np.array(tcs[1:]); A_ = np.c_[np.cos(2 * np.pi * f * tw), np.sin(2 * np.pi * f * tw), np.ones(len(tw)), tw - tw[0]]; cc_, *_ = np.linalg.lstsq(A_, vu[1:], rcond=None)
        P('amplifier alone over the record: linear drift %+.4f V/s = %+.3f LSB over the %.0f ms record' % (cc_[3], cc_[3] * (tw[-1] - tw[0]) / lsb, (tw[-1] - tw[0]) * 1e3))
        if os.environ.get('R2A_HANDOFF_ONLY'): sys.exit(0)
    b0 = S1.builder(ck, sl, tgate=True)
    bld = (lambda lines, meta: b0(lines, meta).replace('\n.save ', '\n' + '\n'.join(ic) + '\n.save ', 1)) if ic else b0
    e = X.Exp(name, ck, 1, tcs, T, bld, [list(vu)], cal, resume_last=False)
    X.closed_loop([e], log=P, tag=name, maxpass=14, wall=5400.0)
    if e.failed:
        P('RESULT %s: FAILED after %d passes: %s' % (name, e.npass, e.failed))
    else:
        w = e.wave; c = e.codes()[0].astype(float)[1:]; vo = w.at('v(out0)', np.array(tcs))[1:]; ci = np.floor(vo / lsb)
        P('closed loop: %d passes, %d bit corrections, unresolved decisions %d, codes %d..%d; code - ideal code of the amplifier output: mean %+.2f, min %+d, max %+d; loaded - unloaded output mean %+.3f LSB' %
          (e.npass, e.nfix, int(e.unres.sum()), c.min(), c.max(), np.mean(c - ci), int((c - ci).min()), int((c - ci).max()), np.mean(vo - vu[1:]) / lsb))
        s = spectrum((c + 0.5) * lsb, M); r0 = enob_lines('RESULT %s codes, NO amplifier noise' % name, s, P)
        pn = -10 * np.log10(10 ** (-s['sndr'] / 10) + vn ** 2 / (s['amp'] ** 2 / 2)); raw = (pn - 1.76) / 6.02
        P('RESULT %s codes WITH the amplifier noise ESTIMATE (%.3f mV rms, analytic): SNDR %.2f dB -> ENOB raw %.2f, FS(3.3 V) %.2f, FS(usable 0.5 V pk) %.2f bit' %
          (name, vn * 1e3, pn, raw, raw + np.log2(1.65 / s['amp']), raw + np.log2(0.5 / s['amp'])))
        def lowbins(y):
            Y = np.abs(np.fft.rfft(y - np.mean(y))) ** 2; return ' '.join('bin %d %.1f dBc' % (k, 10 * np.log10(Y[k] / Y[M])) for k in (1, 2) if k != M)
        P('RESULT %s low-frequency bins (drift) vs the signal: codes %s | amplifier output %s' % (name, lowbins(c), lowbins(vo)))
        sa = spectrum(vo, M); enob_lines('RESULT %s amplifier output alone (unquantised)' % name, sa, P)
        sq = spectrum((ci + 0.5) * lsb, M); enob_lines('RESULT %s amplifier output through an IDEAL 12-bit quantiser' % name, sq, P)
        np.savez(os.path.join(R.BIG, name + '.npz'), codes=c, vo=vo, vu=vu[1:], M=M, N=N, ae=ae, vn=vn)
        np.savetxt(os.path.join(R.OUT, name + '_codes.txt'), np.c_[vo, c], fmt=['%.9f', '%d'], header='amp_out_at_sampling_instant code (frames 1..N)')
        open(os.path.join(R.OUT, 'enob_summary.log'), 'a').write(('%s %s CHAIN' + (' SETTLED (%.1f tau_lo)' % nts if nts > 0 else '') + ' %.0f mV pk N=%d M=%d: SNDR %.2f SFDR %.2f HD2 %.1f HD3 %.1f dB (no amp noise) ENOB raw %.2f | with amp noise %.3f mV: SNDR %.2f ENOB raw %.2f FS3.3 %.2f FSusable %.2f | log %s\n') %
                                                                (time.strftime('%Y-%m-%d %H:%M'), ck, APK * 1e3, N, M, s['sndr'], s['sfdr'], s['hd2'], s['hd3'], r0[0], vn * 1e3, pn, raw, raw + np.log2(1.65 / s['amp']), raw + np.log2(0.5 / s['amp']), os.path.relpath(logf, lptb.REPO)))
    P('# wall %.0f s' % (time.time() - t00))
    open(logf, 'w').write('\n'.join(out) + '\n')
