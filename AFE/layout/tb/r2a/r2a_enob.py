#!/usr/bin/env python3
"""R2A item 1(a): ENOB of ONE extracted adc_ch ALONE: coherent sine from an IDEAL source at the ADC input (SIN source, mid 1.65 V), N + 1 frames of 250 us (4 kS/s) in ONE transient,
closed-loop PWL replay (x2lib), SCLK 2 MHz, D3 / STA timing of the corner, ideal supply.  Frame 0 (from the DC operating point) is discarded; frames 1..N are the record (coherent: M cycles in N).
The record is simulated as N / 16 transients of 16 samples, each preceded by a dummy conversion of the previous sample with the SIN phase shifted accordingly (see the code).
Spectrum (no window, coherent): SNDR, SFDR (largest non-signal bin), HD2 / HD3 (aliased bins), ENOB raw = (SNDR - 1.76) / 6.02 for THIS amplitude;
ENOB FS(3.3 V) = raw + log2(1.65 V / A_code) (referred to the converter's full scale 0 .. VDD, the X2 S3 convention);
ENOB FS(usable) = raw + log2(0.5 V / A_code) (referred to the usable input range 1.15 .. 2.15 V, 0.5 V pk).
Also the same samples through an IDEAL 12-bit quantiser (reference) and the code error vs. the ideal-quantiser code.
usage: r2a_enob.py <typ|ff85|ss-40> <A_pk_V> [N=256] [M=13]    -> sim/r2a/enob_<ck>_<mV>mV_N<N>.log, summary line appended to sim/r2a/enob_summary.log"""
import os, sys, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2astair as S
R, X, A = S.R, S.X, S.A
VMID = float(os.environ.get('R2A_VMID', '1.65')); PH = 17.0; CH = 16      # R2A_VMID: mid level of the sine (default 1.65 V; names get _mid<mV> when set)                              # sine phase [deg] at t = 0: avoids samples exactly at the zero crossings


def spectrum(y, M):
    """coherent spectrum of the record y (signal in bin M) -> dict(sndr, sfdr, hd2, hd3, amp)"""
    N = len(y); Y = np.fft.rfft(y - np.mean(y)) / N * 2; p = np.abs(Y) ** 2 / 2; ps = p[M]; pn = p[1:].sum() - ps
    al = lambda k: (k * M) % N if (k * M) % N <= N // 2 else N - (k * M) % N
    q = p.copy(); q[0] = 0; q[M] = 0
    return dict(sndr=10 * np.log10(ps / pn), sfdr=10 * np.log10(ps / q.max()), spur_bin=int(np.argmax(q)), hd2=10 * np.log10(p[al(2)] / ps), hd3=10 * np.log10(p[al(3)] / ps), amp=float(np.abs(Y[M])))


def enob_lines(tag, s, P, fsu=0.5, fs=1.65):
    raw = (s['sndr'] - 1.76) / 6.02
    P('%s: SNDR %.2f dB, SFDR %.2f dB (largest spur bin %d), HD2 %.1f dBc, HD3 %.1f dBc, amplitude %.2f mV pk -> ENOB raw %.2f, FS(3.3 V) %.2f, FS(usable 0.5 V pk) %.2f bit' %
      (tag, s['sndr'], s['sfdr'], s['spur_bin'], s['hd2'], s['hd3'], s['amp'] * 1e3, raw, raw + np.log2(fs / s['amp']), raw + np.log2(fsu / s['amp'])))
    return raw, raw + np.log2(fs / s['amp']), raw + np.log2(fsu / s['amp'])


if __name__ == '__main__':
    ck = sys.argv[1]; apk = float(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 256; M = int(sys.argv[4]) if len(sys.argv) > 4 else 13
    vdd = X.COR[ck][2]; lsb = vdd / 4096; f = M * 4000.0 / N; t00 = time.time(); out = []
    name = 'enob_%s_%dmV_N%d' % (ck, round(apk * 1e3), N) + ('_mid%d' % round(VMID * 1e3) if 'R2A_VMID' in os.environ else ''); logf = os.path.join(R.OUT, name + '.log')
    def P(s): print(s, flush=True); out.append(s)
    P('# R2A %s %s %s: ADC ALONE, extracted %s, IDEAL sine source %.4f V + %.4f V pk, %.4f Hz (M = %d of N = %d at 4 kS/s), phase %g deg, frame 0 discarded, SCLK 2 MHz, timing %s, abstol 1e-12' %
      (name, X.COR[ck], time.strftime('%Y-%m-%d %H:%M'), os.path.relpath(R.PEX_ADC, R.lptb.REPO), VMID, apk, f, M, N, PH, X.TIM[X.COR[ck][3]]))
    cal = X.Cal(vdd); P('predictor ' + R.seed_cal(X, ck, cal))
    # the record is cut into transients of CH samples; each starts with a DUMMY frame that converts the PRECEDING sample of the record (global frame k0 - 1; frame 0 of the record is the
    # conversion from the DC operating point), with the SIN phase shifted so that local time t is global time t + (k0 - 1) TFR: every recorded conversion sees the same history (one
    # previous conversion of the same sine) as in one continuous record (ideal source; the TG tracks for ~245 us before each sample)
    tcs = [20e-9 + k * S.TFR for k in range(CH + 1)]
    probe = X.Exp('probe', ck, 1, tcs, S.T, lambda l, m: '', [[VMID] * (CH + 1)], cal, resume_last=False); probe.netlist(); ts0 = probe.meta['tsamp'] + X.TIM[X.COR[ck][3]]['dtg']
    def bld(ph):
        src = 'Vin0 vin0 vssi SIN(%.6g %.9g %.9g 0 0 %.9g)' % (VMID, apk, f, ph)
        def build(lines, meta):
            L = X.header(ck, 'R2A ADC alone sine', amp=False, gmin='1e-16') + X.supply(vdd) + [src] + X.adc_cell(0, 'vin0', ref='cref') + lines
            L += X.tail(['v(t0)', 'v(ci0)', 'v(cq0)', 'v(cqn0)'], meta['tcap'].max() + 3e-9, '1u', tstep='20p')
            return '\n'.join(L) + '\n'
        return build
    exps = []; vs = []
    for k0 in range(1, N + 1, CH):
        sh = (k0 - 1) * S.TFR; ph = (PH + 360.0 * f * sh) % 360.0
        v = VMID + apk * np.sin(2 * np.pi * f * (ts0 + sh) + np.deg2rad(PH)); vs.append(v[1:])
        exps.append(X.Exp('%s_%03d' % (name, k0 // CH), ck, 1, tcs, S.T, bld(ph), [list(v)], cal, resume_last=False))
    vs = np.concatenate(vs)[:N]
    P('%d transients of %d samples + 1 dummy frame each' % (len(exps), CH))
    X.closed_loop(exps, log=P, tag=name, maxpass=14, wall=5400.0, keep_wave=False)
    fl = [x for x in exps if x.failed]
    e = exps[0]; e.failed = '; '.join('%s: %s' % (x.name, x.failed) for x in fl) if fl else None
    e.npass = max(x.npass for x in exps); e.nfix = sum(x.nfix for x in exps)
    e.unres = np.concatenate([x.unres[:, 1:] for x in exps], axis=1)
    codes_all = np.concatenate([x.codes()[0][1:] for x in exps])[:N]
    if e.failed:
        P('RESULT %s: FAILED after %d passes: %s' % (name, e.npass, e.failed))
    else:
        c = codes_all.astype(float); v = vs; ci = np.floor(v / lsb)
        P('closed loop: %d passes, %d bit corrections, unresolved decisions %d, codes %d..%d; code - ideal code: mean %+.2f, min %+d, max %+d' %
          (e.npass, e.nfix, int(e.unres.sum()), c.min(), c.max(), np.mean(c - ci), int((c - ci).min()), int((c - ci).max())))
        s = spectrum((c + 0.5) * lsb, M); r = enob_lines('RESULT %s codes' % name, s, P)
        sq = spectrum((ci + 0.5) * lsb, M); rq = enob_lines('RESULT %s IDEAL 12-bit quantiser, same samples' % name, sq, P)
        np.savez(os.path.join(R.BIG, name + '.npz'), codes=c, vin=v, M=M, theta=cal.theta, alpha=cal.alpha, c0=cal.c0, gw=cal.gw)
        np.savetxt(os.path.join(R.OUT, name + '_codes.txt'), np.c_[v, c], fmt=['%.9f', '%d'], header='vin_at_sampling_instant code (frames 1..N)')
        open(os.path.join(R.OUT, 'enob_summary.log'), 'a').write(('%s %s ADC-alone A=%.3f V' + ('' if VMID == 1.65 else ' around %.4f V' % VMID) + ' N=%d M=%d: SNDR %.2f SFDR %.2f HD2 %.1f HD3 %.1f dB | ENOB raw %.2f FS3.3 %.2f FSusable %.2f | ideal quantiser SNDR %.2f | log %s\n') %
                                                                (time.strftime('%Y-%m-%d %H:%M'), ck, apk, N, M, s['sndr'], s['sfdr'], s['hd2'], s['hd3'], r[0], r[1], r[2], sq['sndr'], os.path.relpath(logf, R.lptb.REPO)))
    P('# wall %.0f s' % (time.time() - t00))
    open(logf, 'w').write('\n'.join(out) + '\n')
