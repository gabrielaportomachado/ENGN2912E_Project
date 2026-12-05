#!/usr/bin/env python3
"""R2A item 2: static transfer of ONE extracted adc_ch (AFE/layout/sim/flow/adc_ch.pex.spice), ADC alone, ideal source and supply, closed-loop PWL replay (x2lib), D3 frame / STA timing of
the corner, frames of 250 us (4 kS/s), SCLK 2 MHz.  Inputs as a staircase (r2astair.py: many conversions per transient, frame 0 of each transient discarded).
Stage 1 (coarse + step points): 0.02 .. VDD-0.02 V on a 12-LSB pitch (or the pitch given) with irregular sub-LSB positions, and around every 512-multiple B (512 .. 3584) the 16 inputs of
         x2_inl_step.py / tb_adc_steps.py (B + off + 5k + 2.5 + 0.31 sin 1.3k, k = -8..7; off = the code offset measured in L1b) instead of the coarse points.
Stage 2 (dense windows): around the transition B-1 -> B of every 64-multiple B (bits 6-11 boundaries, B = 64 .. 4032), predicted from stage 1, 16 inputs on a 0.25-LSB pitch over
         [-1.5, +0.5) LSB (offset 0.125 LSB: transitions B-1 (at about -1) and B (at 0) inside).  A window without code >= B is extended by [+0.5, +2.5), one without code < B-1 by [-3.5, -1.5) LSB (8 more inputs).
Outputs: sim/r2a/lin_<ck>.log (summary), $AFE_SCRATCH/r2a/lin_<ck>.npz (all conversions: vin, code, T, x12, stage), sim/r2a/lin_<ck>.json (numbers).
usage: r2a_lin.py <typ|ff85|ss-40> [stage=all|1|2] [coarse pitch in LSB, default 12]"""
import os, sys, time, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2astair as S
R, X, A = S.R, S.X, S.A
OFF = {'typ': 32.6, 'ff85': 42.2, 'ss-40': 23.4}                       # -code_offset_lsb of L1b (sim/post/adc_codes.json): only places the inputs
SEED = {'typ': (-30.68, 0.9768), 'ff85': (-40.67, 0.9752), 'ss-40': (-22.08, 0.9779)}    # theta [LSB], alpha of L1b: first-pass predictor only
CH = 16                                                                 # conversions per transient (short transients: fewer re-runs, faster per frame)


def run_set(ck, vins, tag, cal, log):
    """vins in any order -> arrays (vin, code, T, x12) in the order given; chunks of CH conversions, run as one closed-loop set (2 ngspice at a time)"""
    exps = []
    for i in range(0, len(vins), CH):
        v = list(vins[i:i + CH]); v = [v[0]] + v
        tcs = [20e-9 + k * S.TFR for k in range(len(v))]
        exps.append(X.Exp('%s_%03d' % (tag, i // CH), ck, 1, tcs, S.T, S.builder(ck, v, tcs), [v], cal, resume_last=False))
    X.closed_loop(exps, log=log, tag=tag, maxpass=14, wall=5400.0, keep_wave=False)
    out = []
    for i, e in enumerate(exps):
        v = vins[i * CH:(i + 1) * CH]
        if e.failed:
            log('CHUNK %s FAILED: %s' % (e.name, e.failed)); out += [(vv, -1, np.nan, np.nan) for vv in v]; continue
        c = e.codes()[0][1:]; x = e.x[0, 1:, 11]
        out += [(vv, int(cc), A.trans_err(cal, vv, xx, int(cc)), xx) for vv, cc, xx in zip(v, c, x)]
    return np.array(out, float)


def stage1_inputs(ck, pitch=12):
    vdd = X.COR[ck][2]; lsb = vdd / 4096; k = np.arange(-8, 8); steps = []; regions = []
    for B in range(512, 4096, 512):
        steps += list((B + OFF[ck] + 5 * k + 2.5 + 0.31 * np.sin(1.3 * k)) * lsb); regions.append(((B + OFF[ck] - 41) * lsb, (B + OFF[ck] + 41) * lsb))
    n = np.arange(int((vdd - 0.04) / (pitch * lsb)) + 1); co = 0.02 + (n * pitch + 0.37 + 0.31 * np.sin(1.7 * n)) * lsb
    co = [v for v in co if v < vdd - 0.02 and not any(a <= v <= b for a, b in regions)]
    return sorted(co), steps


def predict_transitions(ck, d1):
    """level of the transition B-1 -> B for every 64-multiple from the stage-1 conversions: Vin + lsb * (B - code - 0.5 + 0.5) using the nearest conversions BELOW B (code < B), median"""
    lsb = X.COR[ck][2] / 4096; v, c = d1[:, 0], d1[:, 1]; ok = c >= 0; v, c = v[ok], c[ok]; pred = {}
    BL = [int(x) for x in os.environ['R2A_BLIST'].split(',')] if os.environ.get('R2A_BLIST') else range(64, 4096, 64)   # R2B: R2A_BLIST = subset of the 64-multiples for stage 2
    for B in BL:
        sel = (c < B) & (c >= B - 48)
        if sel.sum() < 2: sel = (c < B) & (c >= B - 120)
        if sel.sum() == 0: continue
        pred[B] = float(np.median(v[sel] + (B - c[sel] - 0.5) * lsb))      # e = code + 0.5 - v/lsb is the local code error; transition to B at (B - e) * lsb
    return pred


def windows(pred, lsb, lo=-2.0, hi=2.0):
    W = []
    for B, vb in sorted(pred.items()):
        W += [(B, vb + (q + 0.125) * lsb) for q in np.arange(lo, hi, 0.25)]
    return W


def transitions(v, c):
    """code-based transition levels from a sorted dense set: t[k] = midpoint between the highest input with code < k and the lowest with code >= k (only where both exist and adjacent)"""
    o = np.argsort(v); v, c = v[o], c[o]; t = {}; nonmono = 0
    for i in range(len(v) - 1):
        if c[i + 1] < c[i]: nonmono += 1
        if c[i + 1] > c[i]:
            for k in range(int(c[i]) + 1, int(c[i + 1]) + 1): t[k] = 0.5 * (v[i] + v[i + 1])
    return t, nonmono


if __name__ == '__main__':
    ck = sys.argv[1]; stage = sys.argv[2] if len(sys.argv) > 2 else 'all'; pitch = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    vdd = X.COR[ck][2]; lsb = vdd / 4096; t00 = time.time(); out = []
    logf = os.path.join(R.OUT, 'lin_%s.log' % ck); npz = os.path.join(R.BIG, 'lin_%s.npz' % ck)
    def P(s): print(s, flush=True); out.append(s); open(logf, 'a').write(s + '\n')
    cal = X.Cal(vdd); seedinfo = R.seed_cal(X, ck, cal)
    P('# R2A lin %s %s %s: ADC alone, extracted %s, ideal source / supply, staircase closed-loop replay, 250 us frames, SCLK 2 MHz, timing %s, abstol 1e-12, 1 ngspice thread, <= 2 jobs' %
      (ck, X.COR[ck], time.strftime('%Y-%m-%d %H:%M'), os.path.relpath(R.PEX_ADC, R.lptb.REPO), X.TIM[X.COR[ck][3]]))
    P('predictor ' + seedinfo + '; %d conversions per transient' % CH)
    if stage in ('all', '1'):
        co, st = stage1_inputs(ck, pitch); P('stage 1: %d coarse inputs (%d-LSB pitch) + %d step inputs (7 boundaries x 16)' % (len(co), pitch, len(st)))
        vv = sorted(co + st); d1 = run_set(ck, vv, 'r2l1_%s' % ck, cal, P)
        np.savez(npz, d1=d1, theta=cal.theta, alpha=cal.alpha, c0=cal.c0, gw=cal.gw, obs=np.array(cal.obs, float))
        P('stage 1 done: %d conversions, %d failed, wall %.0f s | predictor %s' % (len(d1), int((d1[:, 1] < 0).sum()), time.time() - t00, cal.fitinfo))
    if stage in ('all', '2'):
        z = np.load(npz); d1 = z['d1']; cal.theta, cal.alpha, cal.c0, cal.gw = float(z['theta']), float(z['alpha']), float(z['c0']), z['gw']; cal.obs = [tuple(r) for r in z['obs']][-3000:]
        pred = predict_transitions(ck, d1); W = windows(pred, lsb, -1.5, 0.5)
        P('stage 2: %d windows x 8 = %d inputs' % (len(pred), len(W)))
        d2 = run_set(ck, [w[1] for w in W], 'r2l2_%s' % ck, cal, P); bs = np.array([w[0] for w in W])
        # extension of windows that miss the transition B-1 -> B
        ext = []
        for B in sorted(pred):
            m = (bs == B) & (d2[:, 1] >= 0); c = d2[m, 1]
            if len(c) == 0: continue
            if c.min() >= B - 1: ext += [(B, pred[B] + (q + 0.125) * lsb) for q in np.arange(-3.5, -1.5, 0.25)]
            if c.max() < B: ext += [(B, pred[B] + (q + 0.125) * lsb) for q in np.arange(0.5, 2.5, 0.25)]
        if ext:
            P('stage 2 extension: %d windows missed their transition: %d more inputs (%s)' % (len(ext) // 8, len(ext), sorted(set(e[0] for e in ext))))
            d2 = np.vstack([d2, run_set(ck, [w[1] for w in ext], 'r2l3_%s' % ck, cal, P)]); bs = np.r_[bs, [w[0] for w in ext]]
        np.savez(npz, d1=d1, d2=d2, b2=bs, theta=cal.theta, alpha=cal.alpha, c0=cal.c0, gw=cal.gw, obs=np.array(cal.obs, float))
        P('stage 2 done: %d conversions, %d failed, wall %.0f s | predictor %s' % (len(d2), int((d2[:, 1] < 0).sum()), time.time() - t00, cal.fitinfo))
    P('# wall %.0f s' % (time.time() - t00))
