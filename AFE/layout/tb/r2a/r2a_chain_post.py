#!/usr/bin/env python3
"""R2A item 1(b) post-processing (no simulation): the chain record of r2a_chain.py ($AFE_SCRATCH/r2a/chain_<ck>_N<N>.npz) with the SLOW DRIFT of the amplifier output removed.
Least-squares fit of [cos, sin at bin M, 1, t, t^2] to the record; the fitted t / t^2 drift is subtracted, then the same coherent spectrum as r2a_enob.spectrum.  The drift is the start transient /
slow settling of the extracted amplifier after the DC operating point (TPRE 5 ms), present in the unquantised amplifier output too; it is a test-bench property, so this number is
reported NEXT TO the raw one, never instead of it.  Amplifier noise added analytically as in r2a_chain.py.
usage: r2a_chain_post.py <ck> <N>   -> appends to sim/r2a/chain_<ck>_N<N>.log and sim/r2a/enob_summary.log"""
import os, sys, time, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
OUT = os.path.normpath(os.path.join(H, '..', '..', 'sim', 'r2a')); BIG = os.path.join(os.environ.get('AFE_SCRATCH', '/tmp/rev2_scratch'), 'r2a')
def spectrum(y, M):
    N = len(y); Y = np.fft.rfft(y - np.mean(y)) / N * 2; p = np.abs(Y) ** 2 / 2; ps = p[M]; pn = p[1:].sum() - ps
    al = lambda k: (k * M) % N if (k * M) % N <= N // 2 else N - (k * M) % N
    q = p.copy(); q[0] = 0; q[M] = 0
    return dict(sndr=10 * np.log10(ps / pn), sfdr=10 * np.log10(ps / q.max()), spur_bin=int(np.argmax(q)), hd2=10 * np.log10(p[al(2)] / ps), hd3=10 * np.log10(p[al(3)] / ps), amp=float(np.abs(Y[M])))
ck, N = sys.argv[1], int(sys.argv[2]); z = np.load(os.path.join(BIG, 'chain_%s_N%d.npz' % (ck, N))); M = int(z['M']); vn = float(z['vn']); lsb = 3.3 / 4096
k = np.arange(N); u = k / N - 0.5; A = np.c_[np.cos(2 * np.pi * M * k / N), np.sin(2 * np.pi * M * k / N), np.ones(N), u, u ** 2]
L = []
for nm, y in (('codes', (z['codes'] + 0.5) * lsb), ('amplifier output alone (unquantised)', z['vo'])):
    c, *_ = np.linalg.lstsq(A, y, rcond=None); drift = A[:, 3:] @ c[3:]; s = spectrum(y - drift, M); raw = (s['sndr'] - 1.76) / 6.02
    L.append('RESULT chain_%s_N%d %s, slow drift (t, t^2 over the record: %.2f mV peak-to-peak) REMOVED: SNDR %.2f dB, SFDR %.2f dB (spur bin %d), HD2 %.1f dBc, HD3 %.1f dBc -> ENOB raw %.2f, FS(3.3 V) %.2f, FS(usable 0.5 V pk) %.2f bit' %
             (ck, N, nm, (drift.max() - drift.min()) * 1e3, s['sndr'], s['sfdr'], s['spur_bin'], s['hd2'], s['hd3'], raw, raw + np.log2(1.65 / s['amp']), raw + np.log2(0.5 / s['amp'])))
    if nm == 'codes':
        pn = -10 * np.log10(10 ** (-s['sndr'] / 10) + vn ** 2 / (s['amp'] ** 2 / 2)); r2 = (pn - 1.76) / 6.02
        L.append('RESULT chain_%s_N%d codes, drift removed, WITH the amplifier noise ESTIMATE (%.3f mV rms, analytic): SNDR %.2f dB -> ENOB raw %.2f, FS(3.3 V) %.2f, FS(usable 0.5 V pk) %.2f bit' %
                 (ck, N, vn * 1e3, pn, r2, r2 + np.log2(1.65 / s['amp']), r2 + np.log2(0.5 / s['amp'])))
        open(os.path.join(OUT, 'enob_summary.log'), 'a').write('%s %s CHAIN drift removed N=%d: SNDR %.2f SFDR %.2f dB ENOB raw %.2f | with amp noise: SNDR %.2f ENOB raw %.2f FS3.3 %.2f FSusable %.2f | r2a_chain_post.py\n' %
                                                                (time.strftime('%Y-%m-%d %H:%M'), ck, N, s['sndr'], s['sfdr'], raw, pn, r2, r2 + np.log2(1.65 / s['amp']), r2 + np.log2(0.5 / s['amp'])))
for l in L: print(l)
open(os.path.join(OUT, 'chain_%s_N%d.log' % (ck, N)), 'a').write('\n'.join(L) + '\n')
