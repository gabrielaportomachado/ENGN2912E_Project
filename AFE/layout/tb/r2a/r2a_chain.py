#!/usr/bin/env python3
"""R2A item 1(b): ENOB of the CHAIN electrode -> code, one channel, transistor level, extracted amp_ch (AFE/layout/sim/flow/amp_ch.pex.spice, design convention of lptb.amp_x2_env:
pseudo-resistor junction area stripped, node guesses of a power-up run) + routing TGATE (record, closed) + extracted adc_ch (lptb.adc_env), real bias_genc, ideal 3.3 V supply.
Method = X2 S3 (AFE/adc/scripts/x2_s3.py) / top_e2e (x2_s1 builder with the TGATE): electrode sine from its zero crossing at t = 0, TPRE 5 ms, then N + 1 frames at 4 kS/s (frame 0 discarded),
SCLK 2 MHz, closed-loop PWL replay; the electrode amplitude is set so that the ADC input is 450 mV pk with the as-built end-to-end gain of L3b (sim/post/top_e2e.json gain_sine_code_db).
Amplifier noise is NOT in a transient run: it is added ANALYTICALLY as in X2 S3 (white, output-referred rms VN = the X2 S3 / D5 value x the post-layout / pre-layout ratio of the amplifier input
noise of tb_amp_noise.py, sim/post/amp_noise.json vs baseline/amp_noise.json).  ENOB raw and FS-referred as r2a_enob.py.
usage: r2a_chain.py <typ|ff85|ss-40> [N=256] [M=3]   -> sim/r2a/chain_<ck>_N<N>.log, summary in sim/r2a/enob_summary.log"""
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
    ck = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 256; M = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    vdd = X.COR[ck][2]; lsb = vdd / 4096; f = M * 4000.0 / N; tpre = 5e-3; t00 = time.time(); out = []
    name = 'chain_%s_N%d' % (ck, N); logf = os.path.join(R.OUT, name + '.log')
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
    g = 10 ** (json.load(open(os.path.join(lptb.POST, 'top_e2e.json')))['corners'][ck]['values']['gain_sine_code_db'] / 20); ae = 0.45 / g
    P('# R2A %s %s %s: CHAIN electrode -> TGATE -> extracted amp_ch %s -> extracted adc_ch %s; electrode sine %.2f uV pk (450 mV pk / as-built gain %.1f V/V), %.4f Hz (M = %d of N = %d), TPRE 5 ms, '
      'SCLK 2 MHz, tmax %s, abstol 1e-12 | amplifier noise analytic: %.3f mV rms at the output (X2 S3 %.2f mV x post/pre %.4f)' %
      (name, X.COR[ck], time.strftime('%Y-%m-%d %H:%M'), os.path.relpath(R.PEX_AMP, lptb.REPO), os.path.relpath(R.PEX_ADC, lptb.REPO), ae * 1e6, g, f, M, N, S1.TMAX, vn * 1e3, VN_S3[ck] * 1e3, post / pre))
    cal = X.Cal(vdd); P('predictor ' + R.seed_cal(X, ck, cal))
    tcs = [tpre + k * TFR for k in range(N + 1)]; sl = ['Vsin0 esa0 tis SIN(0 %.9e %.9g 0 0 0)' % (ae, f), 'Vstp0 es0 esa0 0']
    L = X.header(ck, 'R2A chain: amplifier alone (first-pass prediction)', amp=True, gmin='1e-16') + X.supply(vdd) + X.ref_electrode() + X.bias() + X.amp_channel(0, sl) + ['Cl out0 vssi 20f'] + X.tail(['v(out0)'], tcs[-1] + 1e-6, '2u', tstep='1u')
    r = X.run_jobs([('amp', '\n'.join(L) + '\n')], tag='r2c_amp_%s' % ck, wall=5400.0)['amp']
    if not r['ok']:
        P('RESULT %s: amplifier-only run FAILED %s' % (name, r['tail'])); open(logf, 'w').write('\n'.join(out) + '\n'); sys.exit(1)
    vu = X.Wave(r['raw']).at('v(out0)', np.array(tcs)); P('amplifier alone: output at the %d sampling instants %.4f..%.4f V, wall %.0f s' % (N + 1, vu.min(), vu.max(), r['wall']))
    e = X.Exp(name, ck, 1, tcs, T, S1.builder(ck, sl, tgate=True), [list(vu)], cal, resume_last=False)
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
        sa = spectrum(vo, M); enob_lines('RESULT %s amplifier output alone (unquantised)' % name, sa, P)
        sq = spectrum((ci + 0.5) * lsb, M); enob_lines('RESULT %s amplifier output through an IDEAL 12-bit quantiser' % name, sq, P)
        np.savez(os.path.join(R.BIG, name + '.npz'), codes=c, vo=vo, vu=vu[1:], M=M, N=N, ae=ae, vn=vn)
        np.savetxt(os.path.join(R.OUT, name + '_codes.txt'), np.c_[vo, c], fmt=['%.9f', '%d'], header='amp_out_at_sampling_instant code (frames 1..N)')
        open(os.path.join(R.OUT, 'enob_summary.log'), 'a').write('%s %s CHAIN 450 mV pk N=%d M=%d: SNDR %.2f SFDR %.2f HD2 %.1f HD3 %.1f dB (no amp noise) ENOB raw %.2f | with amp noise %.3f mV: SNDR %.2f ENOB raw %.2f FS3.3 %.2f FSusable %.2f | log %s\n' %
                                                                (time.strftime('%Y-%m-%d %H:%M'), ck, N, M, s['sndr'], s['sfdr'], s['hd2'], s['hd3'], r0[0], vn * 1e3, pn, raw, raw + np.log2(1.65 / s['amp']), raw + np.log2(0.5 / s['amp']), os.path.relpath(logf, lptb.REPO)))
    P('# wall %.0f s' % (time.time() - t00))
    open(logf, 'w').write('\n'.join(out) + '\n')
