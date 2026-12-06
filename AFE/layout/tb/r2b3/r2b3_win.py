#!/usr/bin/env python3
"""R2B3 step 4 (ablation runner, copy of r2b_drv.py with the design K2 netlists / R2B3_INC variants): R2B step 1: per-bit DAC bottom-plate driver sizing on the SCHEMATIC ADC (design cells of AFE/adc/spice, dac_sw replaced by a candidate copy), ADC alone, ideal source and supply,
closed-loop staircase replay of R2A (r2a_lin.run_set: 16 conversions per transient, frame 0 discarded, 250 us frames, SCLK 2 MHz, D3 / STA timing of the corner, abstol 1e-12, 1 thread, <= 2 jobs).
Method = the R2A window method (r2a_extra.py win, R2A_ADC=schematic): stage 0 = 4 conversions to find the code offset of the candidate (wider drivers move it, X2 P2), stage a = 12 inputs at
1 LSB around each boundary B, stage b = 24 inputs at 0.25 LSB over [t - 3.5, t + 2.5) LSB around the stage-a transition t.  Evaluation = r2a_extra.analyse (R2A definitions: local step from the
codes, T jump, missing codes, DNL) plus the predictor's per-bit threshold shift gw (x2lib.Cal: the comparator threshold on x = plate - reference when bit k is 1; logistic fit of all decisions).
usage: r2b_drv.py <cand> <typ|ff85|ss-40> [B,B,...]      cand: a key of CAND (widths per bit b0..b11, dummy)
  -> AFE/layout/sim/r2b/drv_<cand>_<ck>.log / .json, $AFE_SCRATCH/r2b/drv_<cand>_<ck>.npz; the candidate dac_sw in $AFE_SCRATCH/r2b/cand/"""
import os, sys, re, time, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'r2a')); sys.path.insert(0, os.path.join(H, '..', 'r2b'))
REPO = os.path.normpath(os.path.join(H, '..', '..', '..', '..')); ADC = os.path.join(REPO, 'AFE', 'adc', 'spice')
SCR = os.path.join(os.environ.get('AFE_SCRATCH', '/tmp/rev2_scratch'), 'r2b3'); OUT = os.path.join(REPO, 'AFE', 'layout', 'sim', 'r2b3')
os.makedirs(os.path.join(SCR, 'cand'), exist_ok=True); os.makedirs(OUT, exist_ok=True)
RPN = 2.9                                                     # Rp/Rn of pfet_03v3 / nfet_03v3 at L 0.28, W 1u, |Vgs| 3.3 V, |Vds| 10 mV: typ 2.91, ff85 2.72, ss-40 3.11 (sim/r2b/ron.log)
def mk(nb, base_n=1.0, rpn=RPN, lsb_n=1.0, lsb_p=None):
    """widths [um] b0..b11, dummy: bits 6..11 NMOS = base_n * nb[k-6], PMOS = rpn * NMOS; LSB bits and the dummy NMOS lsb_n, PMOS lsb_p (default rpn * lsb_n)"""
    wn = [lsb_n] * 6 + [base_n * x for x in nb] + [lsb_n]; lp = lsb_p if lsb_p is not None else rpn * lsb_n
    wp = [lp] * 6 + [rpn * w for w in wn[6:12]] + [lp]
    return [round(x, 2) for x in wn], [round(x, 2) for x in wp]
CAND = {
    'K0': ([1.0] * 13, [2.0] * 13),                           # as built (dac_sw.spice defaults DSW_WN 1u / DSW_WP 2u): reference
    'K1': mk([1, 1, 1, 1, 1, 1]),                             # matched Ron only (PMOS 2.9u), uniform
    'K2': mk([1, 1, 1, 2, 4, 8]),                             # equal time constant for bits 8..11 (4 units per um of NMOS), bits 6-7 1u
    'K3': mk([1, 1, 2, 4, 8, 16]),                            # equal time constant for bits 7..11 (2 units per um)
    'K4': mk([1, 2, 4, 8, 16, 32]),                           # equal time constant for bits 6..11 (1 unit per um): the area limit case
    'K5': mk([1.2] * 6, lsb_n=1.2),                           # the largest matched single-tile size that fits adc_ch (plan builds: NMOS 1.2 / PMOS 3.5 keeps 219.50 x 103.67 um, 49/49 routed; 1.5 / 4.35 -> 104.40 um, 1 route failed)
}


def write_dac_sw(name, wn, wp):
    s = open(os.path.join(ADC, 'dac_sw.spice')).read()
    s, n1 = re.subn(r'(?m)^\.subckt dac_drv gp gn out vdd vss\s*$', '.subckt dac_drv gp gn out vdd vss wn=1u wp=2u', s)
    blk = re.search(r'(?s)\.subckt dac_drv.*?\.ends dac_drv', s).group(0)
    nb = blk.replace('{DSW_WP', '{wp').replace('DSW_WP*', 'wp*').replace('DSW_WP+', 'wp+').replace('{DSW_WN', '{wn').replace('DSW_WN*', 'wn*').replace('DSW_WN+', 'wn+')
    assert 'DSW_WN' not in nb and 'DSW_WP' not in nb, nb
    s = s.replace(blk, nb)
    def inst(m):
        k = m.group(1); i = 12 if k == 'd' else int(k)
        return '%s wn=%gu wp=%gu' % (m.group(0), wn[i], wp[i])
    s, n2 = re.subn(r'(?m)^Xdv(\d+|d) .* dac_drv', inst, s)
    assert n1 == 1 and n2 == 13, (n1, n2)
    f = os.path.join(SCR, 'cand', 'dac_sw_%s.spice' % name); open(f, 'w').write('* R2B driver candidate %s: wn %s wp %s [um] (b0..b11, dummy)\n' % (name, wn, wp) + s)
    return f


if __name__ == '__main__':
    cand, ck = sys.argv[1], sys.argv[2]
    Bs = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else [64, 128, 256, 512, 1024, 1536, 2048, 2560, 3072, 3584]
    if cand.startswith('PEX'):                                          # PEX<name>: the EXTRACTED adc_ch of file $R2B_PEX (drivers as drawn), same window method (trim check of step 2 / step 4)
        f = os.environ['R2B_PEX']; os.environ['R2A_ADC'] = f; wn, wp = ['as drawn'], ['as drawn']
    else:                                                               # R2B3 ablation runner: SCHEMATIC with the design netlists (K2 + trimmed DAC) or variants of them
        wn, wp = ['design K2'], ['design K2']; f = os.environ.get('R2B3_INC') or 'AFE/adc/spice design netlists'
        os.environ['R2A_ADC'] = 'schematic'
        var = os.environ.get('R2B3_INC')                                # colon list of replacement files (basename decides which cell netlist is replaced: dac_units, dac_sw, comparator_params, comparator, vhalf)
        if var: os.environ['R2B_ADC_INC'] = var
    import r2a_lin as RL
    X = RL.X
    import importlib.util
    spec = importlib.util.spec_from_file_location('r2ax', os.path.join(H, '..', 'r2a', 'r2a_extra.py'))
    src = open(spec.origin).read(); ns = {'__file__': spec.origin}; exec(compile(src.split("if mode == 'ff85fix':")[0].replace("mode = sys.argv[1]", "mode = 'lib'"), spec.origin, 'exec'), ns)
    analyse = ns['analyse']
    vdd = X.COR[ck][2]; lsb = vdd / 4096; t0 = time.time(); tag = 'drv_%s_%s%s' % (cand, ck, os.environ.get('R2B_TAG', '')); logf = os.path.join(OUT, tag + '.log'); open(logf, 'w').close()
    def P(s): print(s, flush=True); open(logf, 'a').write(s + '\n')
    P('# R2B %s %s: ADC alone, %s, ideal staircase, closed-loop replay, %s; boundaries %s' % (tag, time.strftime('%Y-%m-%d %H:%M'), ('EXTRACTED %s' % f) if cand.startswith('PEX') else ('SCHEMATIC (AFE/adc/spice design cells, dac_sw = %s)' % f), X.COR[ck], Bs))
    P('reference of the comparator: %s (R2B_REF)' % os.environ.get('R2B_REF', 'cref')); P('widths [um] b0..b11, dummy: NMOS %s | PMOS %s' % (wn, wp))
    cal = X.Cal(vdd); cal.theta = -27.0 * lsb
    v0 = [(c + 0.37) * lsb for c in (700.3, 1300.6, 2300.2, 3300.8)]
    r0 = RL.run_set(ck, v0, tag + '_0', cal, P); ok = r0[:, 1] >= 0
    off = float(np.median(r0[ok, 0] / lsb - r0[ok, 1] - 0.5)); P('stage 0: codes %s -> code offset %+.2f LSB (code = vin/LSB - offset)' % (r0[:, 1].astype(int).tolist(), -off))
    D, Bl = [r0], [-1] * len(v0)
    va = [(B, (B + off + q + 0.5 + 0.13 * np.sin(1.7 * q)) * lsb) for B in Bs for q in np.arange(-6, 6)]
    ra = RL.run_set(ck, [x[1] for x in va], tag + '_a', cal, P); D.append(ra); Bl += [x[0] for x in va]
    P('stage a done: %d conversions, %d failed, wall %.0f s' % (len(ra), int((ra[:, 1] < 0).sum()), time.time() - t0))
    vb = []
    for B in Bs:
        m = (np.array(Bl[len(v0):]) == B) & (ra[:, 1] >= 0); v, c = ra[m, 0], ra[m, 1]; lo = v[c < B]; hi = v[c >= B]
        if len(lo) == 0 or len(hi) == 0: P('boundary %d: stage a does not straddle (codes %d..%d), window centred on the guess' % (B, c.min(), c.max())); tb = (B + off) * lsb
        else: tb = 0.5 * (lo.max() + hi[hi > lo.max()].min()) if (hi > lo.max()).any() else hi.min()
        vb += [(B, tb + (q + 0.125) * lsb) for q in np.arange(-3.5, 2.5, 0.25)]
    rb = RL.run_set(ck, [x[1] for x in vb], tag + '_b', cal, P); D.append(rb); Bl += [x[0] for x in vb]
    D = np.concatenate(D); Bl = np.array(Bl)
    np.savez(os.path.join(SCR, tag + '.npz'), d=D, b=Bl, ck=ck, theta=cal.theta, alpha=cal.alpha, c0=cal.c0, gw=cal.gw, obs=np.array(cal.obs, float), wn=wn, wp=wp)
    gw = cal.gw / lsb; res = {}
    P('%s done: %d conversions, %d failed, wall %.0f s | predictor %s' % (tag, len(D), int((D[:, 1] < 0).sum()), time.time() - t0, cal.fitinfo))
    P('per-bit threshold shift b11..b0 [LSB]: %s | max |b6..b11| %.2f, max |b0..b11| %.2f | theta0 %+.2f LSB' % (' '.join('%+.2f' % x for x in gw[::-1]), np.abs(gw[6:]).max(), np.abs(gw).max(), cal.theta / lsb))
    for B in Bs:
        m = (Bl == B) & (D[:, 1] >= 0); r = analyse(D[m, 0], D[m, 1], D[m, 2], B, lsb); res[B] = r
        near = {kk: vv for kk, vv in r['dnl'].items() if B - 4 <= kk <= B + 2}
        P('B %4d pitch %.3f | local step %s | T jump %s | missing %s | DNL %s | non-monotonic %d' % (B, r['pitch'], '%+.2f' % r['step'] if r['step'] is not None else '-', '%+.2f' % r['tjump'] if r['tjump'] is not None else '-',
          [kk for kk in r['missing'] if B - 4 <= kk <= B + 2] or 'none', ' '.join('%d:%+.2f' % kv for kv in sorted(near.items())), r['nonmono']))
    st = [abs(r['step']) for r in res.values() if r['step'] is not None]
    P('SUMMARY %s: max |local step| %s over %d boundaries, missing codes %d, max |gw b6..b11| %.2f LSB, code offset %+.2f LSB, wall %.0f s' % (tag, '%.2f' % max(st) if st else '-', len(st),
      sum(len([kk for kk in r['missing'] if B - 4 <= kk <= B + 2]) for B, r in res.items()), np.abs(gw[6:]).max(), -off, time.time() - t0))
    json.dump(dict(cand=cand, ck=ck, wn=wn, wp=wp, gw_lsb=gw.tolist(), theta_lsb=cal.theta / lsb, offset_lsb=-off,
                   B={str(B): dict(step=r['step'], tjump=r['tjump'], missing=[kk for kk in r['missing'] if B - 4 <= kk <= B + 2], dnl={str(kk): vv for kk, vv in r['dnl'].items()}) for B, r in res.items()}),
              open(os.path.join(OUT, tag + '.json'), 'w'), indent=1)
