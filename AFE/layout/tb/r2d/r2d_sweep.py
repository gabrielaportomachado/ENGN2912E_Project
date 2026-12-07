#!/usr/bin/env python3
"""r2d_sweep.py (REVIEW R19 step 2): drive the ADC-main supply model of tb_top_supply.py over (Rd, Rd2, Cm, Cm2) at SCLK 2 / 3 MHz and typ / ff-40, one point after the other
(two post-layout testbenches at once deadlock on the ngspice slots), and append one line per run to a TSV.
usage: python3 AFE/layout/tb/r2d/r2d_sweep.py --points 'name:Rd,Rd2[,Cm_pF,Cm2_pF][|key=value ...]; ...' --corners typ,ff-40 --sclk 3 [--cases alt] --work DIR --tsv FILE
Rd / Rd2 in ohm (ESTIMATES: the PDK decap model has no series resistance). Cm / Cm2 default to the R2C values (42 and 36 units of 1.593 pF).  A point with Rd2 = 0 is a one-branch main rail
(Cm2 and Rd2 omitted).  The base model is AFE/layout/sim/r2c/supply_model_r2c_<corner>.json (Rp, Lp, Rs, Cd, Rd_dac, qdig stay as R2C had them)."""
import os, sys, json, subprocess, argparse, re, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
ap = argparse.ArgumentParser()
ap.add_argument('--points', required=True); ap.add_argument('--corners', default='typ,ff-40'); ap.add_argument('--sclk', default='3'); ap.add_argument('--cases', default='fs,mid,alt')
ap.add_argument('--work', required=True); ap.add_argument('--tsv', required=True)
ap.add_argument('--netlist', default='AFE/layout/sim/flow/adc_ch.pex.spice')
a = ap.parse_args()
CU = 1.593e-12
os.makedirs(a.work, exist_ok=True)
for pt in [p.strip() for p in a.points.split(';') if p.strip()]:
    name, vals = pt.split(':'); extra = vals.split('|')[1:]; vals = vals.split('|')[0]; v = [float(x) for x in vals.split(',')]
    for c in a.corners.split(','):
        m = json.load(open(os.path.join(ROOT, 'AFE/layout/sim/r2c/supply_model_r2c_%s.json' % c)))
        m['Rd'] = v[0]
        if v[1] > 0:
            m['Rd2'] = v[1]
        else:
            m.pop('Rd2', None); m.pop('Cm2', None)
        if len(v) > 2: m['Cm'] = v[2] * 1e-12
        if len(v) > 3 and v[1] > 0: m['Cm2'] = v[3] * 1e-12
        for e in extra:                                  # optional 'key=value' overrides after '|' (e.g. |Lp=1e-9|Rp=1.244: two bond wires per supply pad, ACCEPT.md S-2)
            kk, vv = e.split('='); m[kk] = float(vv)
        m['_kind'] = 'R2D sweep point %s' % name
        out = os.path.join(a.work, 'p_%s_%s_s%s' % (name, c, a.sclk)); os.makedirs(out, exist_ok=True)
        mf = os.path.join(out, 'model.json'); json.dump(m, open(mf, 'w'), indent=1)
        t0 = time.time()
        r = subprocess.run(['timeout', '5400', 'python3', os.path.join(ROOT, 'AFE/layout/tb/tb_top_supply.py'), '--netlist', a.netlist, '--corner', c, '--model', mf, '--sclk', a.sclk, '--cases', a.cases, '--out', out],
                           cwd=ROOT, capture_output=True, text=True)
        txt = r.stdout + r.stderr
        open(os.path.join(out, 'run.out'), 'w').write(txt)
        mm = re.search(r'RESULT top_supply \S+: dcode_max=(\S+)\s+dt_max_lsb=(\S+)\s+dres_max_lsb=(\S+)\s+droop_dac_mv=(\S+)\s+droop_main_mv=(\S+)', txt)
        row = [name, c, a.sclk, a.cases, '%g' % m['Rd'], '%g' % m.get('Rd2', 0), '%.2f' % (m['Cm'] * 1e12), '%.2f' % (m.get('Cm2', 0) * 1e12)] + (list(mm.groups()) if mm else ['FAILED'] * 5) + ['%d s' % (time.time() - t0)]
        open(a.tsv, 'a').write('\t'.join(row) + '\n'); print('\t'.join(row), flush=True)
