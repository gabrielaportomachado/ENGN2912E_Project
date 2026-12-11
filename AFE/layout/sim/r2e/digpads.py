#!/usr/bin/env python3
"""digpads.py (REVIEW R23 step 5): the five digital pads through the PDK cells, SPI at the 2 MHz maximum, 5 corners.
Pad wrappers = AFE/layout/sim/recpad/models/pads_io.spice (in_s: RSTN, SCLK; in_c: DIN, CS; bi_t: DOUT; bond wire 2 nH + 0.25 ohm and 2 pF on the board side, ASSUMED as in R13).
Host: ideal 0 / 3.3 V source, 2 ns edges, 50 ohm source resistance.  Chip side: each input pad drives CIN (the input capacitance of the chip pin, --cin, default 20 fF: ESTIMATE unless measured, see
the report), DOUT pad: A = the data (a 2 MHz-bit-rate pattern changing on the falling SCLK edge), OE = 1, IE = 0, PD = PU = 0, CS = 0, SL = 0, PDRV = 00 (the values afe_dig drives, info.yaml); board load 15 pF.
Measured per corner: Y delay of SCLK / DIN / CS / RSTN (rise / fall, 50 % to 50 %), the skews (DIN - SCLK, CS - SCLK, in_c vs in_s), the pad-node overshoot / undershoot of the host edge, the DOUT delay A -> PAD,
its 10-90 % edge times, the DOUT level at the host's sampling instant (the next SCLK rising edge), and the tri-state leakage of the DOUT pad (OE = 0, pad held at 3.3 V and at 0 V).
usage: python3 AFE/layout/sim/r2e/digpads.py [--cin 20f] [--out DIR]    (writes DIR/digpads.json, digpads.md; decks + raw files in $AFE_SCRATCH/r2e/digpads)"""
import os, sys, json, subprocess, argparse, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
SCR = os.path.join(os.environ.get('AFE_SCRATCH', '/tmp/rev2_scratch'), 'r2e', 'digpads')
PADS = os.path.join(REPO, 'AFE', 'layout', 'sim', 'recpad', 'models', 'pads_io.spice')
PDK = '/foss/pdks/gf180mcuD/libs.tech/ngspice'
CORNERS = {'typ': ('typical', 27, 3.3), 'ff85': ('ff', 85, 3.3), 'ss-40': ('ss', -40, 3.3), 'ff-40': ('ff', -40, 3.6), 'ss125': ('ss', 125, 3.0)}
TS = 500e-9
# chip-side load of each input pad = PEX wire / coupling capacitance of the pin net (grep of AFE/layout/sim/flow-style flat PEX of gds/E02_A.gds) + gate area x Cox of the devices on it (ESTIMATE: Cox 8.6 mF/m2 for 3.3 V,
# 4.3 mF/m2 for 5 V devices): SCLK 68.1 + 25.5 fF, DIN 35.1 + 4.7 fF, CS 114.4 + 107.3 fF, RSTN 405.1 + 406.7 fF
CIN = {'sclk': '94f', 'din': '40f', 'cs': '222f', 'rstn': '812f'}


def deck(c, cin, tstop, leak=None):
    sec, T, V = CORNERS[c]
    L = ['* R2E digital pads %s' % c, '.include %s/design.ngspice' % PDK] + ['.lib %s/sm141064.ngspice %s' % (PDK, s) for s in (sec, 'res_' + sec, 'diode_' + sec, 'moscap_' + sec)] + ['.include %s' % PADS,
         '.options abstol=1e-12 reltol=1e-4 gmin=1e-16 vntol=1e-7 chgtol=1e-17', '.temp %d' % T, 'Vdd vdd 0 DC %g' % V]
    def pwl(name, pts):
        return 'V%s %s 0 PWL(%s)' % (name, name, ' '.join('%.6g %.4g' % p for p in pts))
    # SCLK: 8 periods starting at 1 us, low before / after (mode 0); DIN changes 10 ns after each falling edge; CS falls 150 ns before the first SCLK rising edge, rises 2 us after the 8th falling edge
    t0 = 1e-6; tr = 2e-9; pts = [(0, 0)]; din = [(0, 0)]; bits = [1, 0, 1, 1, 0, 0, 1, 0]
    for k in range(8):
        r = t0 + k * TS; f = r + TS / 2
        pts += [(r, 0), (r + tr, V), (f, V), (f + tr, 0)]
    for k, b in enumerate(bits):
        t = t0 + k * TS - TS / 2 + 10e-9                      # bit k is stable before rising edge k (changes 10 ns after the preceding falling edge)
        din += [(t, din[-1][1]), (t + tr, V * b)]
    t_end = t0 + 8 * TS
    cs = [(0, V), (t0 - 150e-9, V), (t0 - 150e-9 + tr, 0), (t_end + 0.5e-6, 0), (t_end + 0.5e-6 + tr, V)]
    rstn = [(0, 0), (0.2e-6, 0), (0.2e-6 + tr, V)]
    # DOUT data A: changes on falling edges (+20 ns internal clk -> Q, ESTIMATE), pattern
    dat = [(0, V)]; db = [1, 0, 1, 0, 1, 1, 0, 0]
    for k, b in enumerate(db):
        t = t0 + k * TS + TS / 2 + 20e-9
        dat += [(t, dat[-1][1]), (t + 1e-9, V * b)]
    for n, p in (('hsclk', pts), ('hdin', din), ('hcs', cs), ('hrstn', rstn), ('da', dat)):
        L.append(pwl(n, p))
    L += ['Rs1 hsclk esclk 50', 'Rs2 hdin edin 50', 'Rs3 hcs ecs 50', 'Rs4 hrstn erstn 50']
    L += ['Xp_sclk esclk ysclk 0 0 vdd 0 ipad_s', 'Xp_rstn erstn yrstn vdd 0 vdd 0 ipad_s',          # RSTN: PD = 1 (info.yaml), PU = 0
          'Xp_din edin ydin 0 0 vdd 0 ipad_c', 'Xp_cs ecs ycs 0 0 vdd 0 ipad_c']
    for n in ('ysclk', 'yrstn', 'ydin', 'ycs'):
        L.append('C%s %s 0 %s' % (n, n, CIN[n[1:]] if cin == 'pex' else cin))
    L += ['Xp_dout edout da oe 0 0 0 0 0 0 0 ydout_in vdd 0 bipad', 'Cdout edout 0 15p', 'Vdo oe 0 DC %g' % V, 'Cyi ydout_in 0 20f']
    L += ['.save v(esclk) v(ysclk) v(edin) v(ydin) v(ecs) v(ycs) v(erstn) v(yrstn) v(da) v(edout) v(hsclk) v(Xp_sclk.pad) v(Xp_din.pad)', '.control', 'set num_threads=1', 'set wr_singlescale', 'set wr_vecnames',
          'tran 0.2n %g 0 0.5n' % tstop, 'wrdata out.txt v(hsclk) v(esclk) v(ysclk) v(edin) v(ydin) v(ecs) v(ycs) v(erstn) v(yrstn) v(da) v(edout) v(Xp_sclk.pad) v(Xp_din.pad)', 'echo DONE', 'quit', '.endc', '.end']
    return '\n'.join(L) + '\n', dict(t0=t0, V=V, t_end=t_end)


def deck_tri(c, level, cin):
    sec, T, V = CORNERS[c]
    L = ['* R2E DOUT tri-state leakage %s pad at %g V' % (c, level), '.include %s/design.ngspice' % PDK] + ['.lib %s/sm141064.ngspice %s' % (PDK, s) for s in (sec, 'res_' + sec, 'diode_' + sec, 'moscap_' + sec)] + [
         '.include %s' % PADS, '.options abstol=1e-12 reltol=1e-4 gmin=1e-16', '.temp %d' % T, 'Vdd vdd 0 DC %g' % V, 'Vpad edout 0 DC %g' % level, 'Vd da 0 DC 0',
         'Xp_dout edout da oe 0 0 0 0 0 0 0 ydout_in vdd 0 bipad', 'Voe oe 0 DC 0', '.control', 'set num_threads=1', 'op', 'echo LEAK $&i(vpad)', 'quit', '.endc', '.end']
    return '\n'.join(L) + '\n'


def cross(t, v, lvl, rising, t_from=0.0, t_to=1e9):
    m = (t >= t_from) & (t <= t_to)
    tt, vv = t[m], v[m]
    s = (vv[:-1] < lvl) & (vv[1:] >= lvl) if rising else (vv[:-1] > lvl) & (vv[1:] <= lvl)
    i = np.where(s)[0]
    if not len(i):
        return None
    i = i[0]
    return float(tt[i] + (lvl - vv[i]) / (vv[i + 1] - vv[i]) * (tt[i + 1] - tt[i]))


def run_corner(c, cin):
    d = os.path.join(SCR, c); os.makedirs(d, exist_ok=True)
    tstop = 1e-6 + 8 * TS + 2e-6
    txt, p = deck(c, cin, tstop)
    open(os.path.join(d, 'tb.spice'), 'w').write(txt); open(os.path.join(d, '.spiceinit'), 'w').write('set num_threads=1\n')
    r = subprocess.run(['ngspice', '-b', 'tb.spice'], cwd=d, capture_output=True, text=True, timeout=1800)
    if 'DONE' not in r.stdout:
        raise SystemExit('ngspice %s failed: %s' % (c, (r.stdout + r.stderr)[-600:]))
    a = np.loadtxt(os.path.join(d, 'out.txt'), skiprows=1)
    t = a[:, 0]; col = {n: a[:, 1 + i] for i, n in enumerate(['hsclk', 'esclk', 'ysclk', 'edin', 'ydin', 'ecs', 'ycs', 'erstn', 'yrstn', 'da', 'edout', 'psclk', 'pdin'])}
    V = p['V']; h = V / 2; t0 = p['t0']; out = {}
    def delay(ext, y, rising, frm):
        a_ = cross(t, col[ext], h, rising, frm, frm + 200e-9); b_ = cross(t, col[y], h, rising, frm, frm + 200e-9)
        return None if a_ is None or b_ is None else (b_ - a_)
    out['sclk_rise_ns'] = delay('hsclk', 'ysclk', True, t0 - 20e-9)
    out['sclk_fall_ns'] = delay('hsclk', 'ysclk', False, t0 + TS / 2 - 20e-9)
    out['cs_fall_ns'] = delay('ecs', 'ycs', False, t0 - 200e-9)
    out['cs_rise_ns'] = delay('ecs', 'ycs', True, p['t_end'] + 0.5e-6 - 20e-9)
    out['rstn_rise_ns'] = delay('erstn', 'yrstn', True, 0.1e-6)
    # DIN: first rising edge of din (bit 0 = 1 is stable before the first SCLK rising edge; use the first transition: bit0=1 rise, then bit1=0 fall)
    out['din_rise_ns'] = None; out['din_fall_ns'] = None
    tr_ = cross(t, col['edin'], h, True, 0.0, 3e-6); out['din_rise_ns'] = (cross(t, col['ydin'], h, True, tr_ - 20e-9, tr_ + 200e-9) - tr_) if tr_ else None
    tf_ = cross(t, col['edin'], h, False, 0.0, 3e-6); out['din_fall_ns'] = (cross(t, col['ydin'], h, False, tf_ - 20e-9, tf_ + 200e-9) - tf_) if tf_ else None
    for k in list(out):
        if out[k] is not None:
            out[k] *= 1e9
    # skews seen by the chip: DIN valid (Y) relative to the SCLK rising edge at the chip: the margin the pads leave of the 240 ns half-period setup / the 10 ns host hold
    ys_r = cross(t, col['ysclk'], h, True, t0 - 20e-9, t0 + 100e-9)
    yd_c = [x for x in (cross(t, col['ydin'], h, True, 0, 3e-6), ) if x]
    out['din_setup_at_chip_ns'] = float((ys_r - yd_c[0]) * 1e9) if ys_r and yd_c else None             # DIN Y edge (bit 0 rising) to the first SCLK Y rising edge
    ycs_f = cross(t, col['ycs'], h, False, t0 - 400e-9, t0)
    out['cs_lead_at_chip_ns'] = float((ys_r - ycs_f) * 1e9) if ys_r and ycs_f else None               # CS falling Y to SCLK rising Y (host gives 150 ns; the rule is >= 100 ns)
    out['pad_overshoot_v'] = float(max(col['psclk'].max(), col['pdin'].max()) - V)
    out['pad_undershoot_v'] = float(min(col['psclk'].min(), col['pdin'].min()))
    # DOUT
    da, pad = col['da'], col['edout']
    ta_r = cross(t, da, h, True, t0 + 3 * TS, t0 + 8 * TS); tp_r = cross(t, pad, h, True, ta_r - 5e-9, ta_r + 200e-9) if ta_r else None
    ta_f = cross(t, da, h, False, t0, t0 + 8 * TS); tp_f = cross(t, pad, h, False, ta_f - 5e-9, ta_f + 200e-9) if ta_f else None
    out['dout_rise_delay_ns'] = float((tp_r - ta_r) * 1e9) if tp_r and ta_r else None
    out['dout_fall_delay_ns'] = float((tp_f - ta_f) * 1e9) if tp_f and ta_f else None
    def edge(rising, t_from):
        a_ = cross(t, pad, 0.1 * V if rising else 0.9 * V, rising, t_from, t_from + 200e-9); b_ = cross(t, pad, 0.9 * V if rising else 0.1 * V, rising, t_from, t_from + 200e-9)
        return float((b_ - a_) * 1e9) if a_ and b_ else None
    out['dout_tr_10_90_ns'] = edge(True, ta_r - 5e-9) if ta_r else None
    out['dout_tf_90_10_ns'] = edge(False, ta_f - 5e-9) if ta_f else None
    out['dout_overshoot_v'] = float(pad[t > t0].max() - V); out['dout_undershoot_v'] = float(pad[t > t0].min())
    # level at the next rising SCLK edge after each DA change (the host samples there): worst deviation from the data level
    worst = 0.0
    for k, b in enumerate([1, 0, 1, 0, 1, 1, 0, 0]):
        ts = t0 + (k + 1) * TS - 0.5e-9
        worst = max(worst, abs(float(np.interp(ts, t, pad)) - V * b))
    out['dout_level_error_at_sample_v'] = worst
    # tri-state leakage
    for lvl in (0.0, V):
        dd = os.path.join(d, 'tri%g' % lvl); os.makedirs(dd, exist_ok=True)
        open(os.path.join(dd, 'tb.spice'), 'w').write(deck_tri(c, lvl, cin)); open(os.path.join(dd, '.spiceinit'), 'w').write('set num_threads=1\n')
        r = subprocess.run(['ngspice', '-b', 'tb.spice'], cwd=dd, capture_output=True, text=True, timeout=600)
        m = re.search(r'LEAK\s+(\S+)', r.stdout)
        out['dout_tristate_leak_A_at_%gV' % lvl] = float(m.group(1)) if m else None
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--cin', default='pex', help='pex = the per-pin estimate CIN above; or one value for every pin'); ap.add_argument('--out', default=HERE)
    a = ap.parse_args()
    res = {'cin_chip_side': a.cin, 'corners': {}}
    for c in CORNERS:
        res['corners'][c] = run_corner(c, a.cin); print(c, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in res['corners'][c].items()}, flush=True)
    json.dump(res, open(os.path.join(a.out, 'digpads.json'), 'w'), indent=1, sort_keys=True)
