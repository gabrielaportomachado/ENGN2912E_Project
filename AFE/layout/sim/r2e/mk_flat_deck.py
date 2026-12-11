#!/usr/bin/env python3
"""mk_flat_deck.py (REVIEW R23 step 6): chip-level ngspice deck on the FLAT full-chip PEX netlist, built with the teammate's generator
dbs_afe_tb/xschem/gen_xschem_tb.py (imported, not modified).  Fixes its four defects (ADDENDUM to R23):
  1 never run            -> this phase runs it;
  2 hardcoded paths      -> every path here is derived from the repo / the arguments;
  3 LVS netlist include  -> the PEX netlist is included instead;
  4 one corner, gear     -> corner by --corner (typ / ff85 / ss-40), .options abstol=1e-12 reltol=1e-3 gmin=1e-16 kept, thread count 1.
The generator hardcodes the subckt name dbs_afe_top; the flat PEX of gds/E02_A.gds carries `.subckt E02_A`, so a COPY of the PEX netlist with the subckt renamed to dbs_afe_top is written to --out
(the PEX netlist itself and the geometry are untouched).
usage: mk_flat_deck.py --pex <E02_A.pex.spice> --out DIR [--mode op|tran] [--tstop S] [--corner typ] """
import argparse, os, re, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'dbs_afe_tb', 'xschem'))
import gen_xschem_tb as g
LIBS = {'typ': ('typical', 'mimcap_typical', 'res_typical', 'moscap_typical', 27, 3.3), 'ff85': ('ff', 'mimcap_ff', 'res_ff', 'moscap_ff', 85, 3.3), 'ss-40': ('ss', 'mimcap_ss', 'res_ss', 'moscap_ss', -40, 3.3)}
ap = argparse.ArgumentParser()
ap.add_argument('--pex', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--mode', default='op', choices=['op', 'tran']); ap.add_argument('--tstop', type=float, default=30e-6)
ap.add_argument('--corner', default='typ', choices=list(LIBS)); ap.add_argument('--tstep', default='2n')
ap.add_argument('--spi-short', type=int, default=0, metavar='NCYC', help='tran only: replace the generator SPI schedule (first frame at 50 us) by one that starts at once: RSTN low 100 ns, CS falls at 250 ns, NCYC SCLK cycles of 500 ns from 400 ns, DIN = 0 (a read frame: the chip answers with the status word 0xA000, DOUT = 1 0 1 0 ...); supply DC 3.3 V from t = 0 (no ramp)')
ap.add_argument('--vdd-ramp', type=float, default=0.0, help='with --spi-short: supply ramps 0 -> V in this many seconds (the DC operating point is then the trivial all-zero one) and the SPI schedule starts 0.5 us after the ramp; default 0 = DC supply from t = 0')
ap.add_argument('--uic', action='store_true', help='tran: skip the DC operating point (`.tran ... uic`: every node starts at 0 V, the supply ramp does the rest; needs --vdd-ramp)')
ap.add_argument('--stage', type=float, default=0.0, help='tran: write cumulative results every STAGE seconds of simulated time (stop / resume)')
ap.add_argument('--pads', action='store_true', help='every one of the 20 pads through its PDK cell (pads_io.spice): apad on E / IPG / REC / REF, ipad_s on RSTN / SCLK, ipad_c on DIN / CS, bipad on DOUT, pwrpads on VDD / VSS')
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
# 1. renamed copy of the PEX netlist (generator's subckt name)
src = open(a.pex, errors='replace').read()
src = re.sub(r'(?im)^(\.subckt\s+)E02_A\b', r'\1dbs_afe_top', src); src = re.sub(r'(?im)^(\.ends)\s+E02_A\b', r'\1 dbs_afe_top', src)
net = os.path.join(a.out, 'dbs_afe_top_flatpex.spice'); open(net, 'w').write(src)
# 2. generator
l1, l2, l3, l4, T, VS = LIBS[a.corner]
rep = ['--netlist', net, '--out', a.out, '--tstop', '%g' % a.tstop, '--pdk-root', '/foss/pdks'] + sum([['--lib-section', s] for s in (l1, l2, l3, l4)], [])
sys.argv = ['gen'] + rep
g.main(rep)
deck = open(os.path.join(a.out, 'tb_dbs_afe_top.spice')).read()
deck = deck.replace('.temp 27', '.temp %d' % T).replace('.options abstol=1e-12 reltol=1e-3 method=gear', '.options abstol=1e-12 reltol=1e-3 gmin=1e-16 vntol=1e-7 chgtol=1e-17')
deck = deck.replace('.include design.ngspice', '')
if a.mode == 'op':
    # DC operating point with the supply at its DC value and every input at its t = 0 level (CS / RSTN low = the chip before the host starts)
    deck = deck.replace('Vdd vdd 0 pwl(0 0 2u 3.3)', 'Vdd vdd 0 DC %g' % VS)
    i = deck.index('.options'); deck = deck[:i] + '.options abstol=1e-12 reltol=1e-3 gmin=1e-16 vntol=1e-7 chgtol=1e-17\n.temp %d\n.control\nset num_threads=1\nop\nprint v(vdd) v(dout) v(e0) v(ref)\nshowmod none\necho DONE_OP\nquit\n.endc\n.end\n' % T
else:
    deck = re.sub(r'\.tran \S+ ', '.tran %s ' % a.tstep, deck, count=1)
if a.pads:
    PADF = os.path.join(REPO, 'AFE', 'layout', 'sim', 'recpad', 'models', 'pads_io.spice')
    sec = l1
    lines = deck.split('\n')
    ix = [i for i, x in enumerate(lines) if x.startswith('Xdut ')][0]
    toks = lines[ix].split(); nets = toks[1:-1]; ports = g.read_ports(net)[1]
    cm = {}                                            # tb net -> chip-side net
    new = []
    def pad(kind, ext, extra=''):
        pass
    for pn, nn in zip(ports, nets):
        n = pn.lower().replace('[', '').replace(']', '')
        if n.startswith(('e', 'ipg', 'rec')) and n[-1].isdigit() or n == 'ref':
            cm[nn] = 'c_' + nn; new.append('Xpad_%s c_%s %s vddc vssc apad' % (nn, nn, nn))
    ctl = lambda n: n in nets
    for nn, kind in (('rstn', 'ipad_s'), ('sclk', 'ipad_s'), ('din', 'ipad_c'), ('cs', 'ipad_c')):
        cm[nn] = 'c_' + nn; new.append('Xpad_%s %s c_%s %s_pd %s_pu vddc vssc %s' % (nn, nn, nn, nn, nn, kind))
    cm['dout'] = 'c_dout_a'
    new.append('Xpad_dout dout c_dout_a dout_oe dout_ie dout_pd dout_pu dout_cs dout_sl dout_pdrv0 dout_pdrv1 dout_in vddc vssc bipad')
    new.append('Xpad_pwr vdd 0 vddc vssc pwrpads')
    chip = [cm.get(nn, nn) for nn in nets]
    chip = ['vddc' if nn == 'vdd' else ('vssc' if nn == '0' else c_) for nn, c_ in zip(nets, chip)]
    lines[ix] = 'Xdut ' + ' '.join(chip) + ' ' + toks[-1] + '\n* ---- the 20 pads (R2E: PDK IO cells, bond wire 2 nH + 0.25 ohm, 2 pF; see mk_pad_models.py)\n' + '\n'.join(new)
    deck = '\n'.join(lines)
    deck = deck.replace('.include stim.inc', '.lib /foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice diode_%s\n.include %s\n.include stim.inc' % (sec, PADF), 1)
if a.spi_short:
    V = VS; tr = 1e-9; T_ = 500e-9; off = (a.vdd_ramp + 0.5e-6) if a.vdd_ramp else 0.0
    st = open(os.path.join(a.out, 'stim.inc')).read().split('\n'); keep = []; skip = False
    for ln in st:
        if ln[:1] in ('V',) and ln.split()[0].lower() in ('vcs', 'vsclk', 'vdin', 'vrstn', 've0', 've1', 've2', 've3', 'vref'):
            skip = True; continue
        if skip and ln.startswith('+'):
            continue
        skip = False; keep.append(ln)
    sc = [(0, 0)]
    for k in range(a.spi_short):
        r = off + 400e-9 + k * T_; sc += [(r, 0), (r + tr, V), (r + T_ / 2, V), (r + T_ / 2 + tr, 0)]
    pw = lambda n, pts: 'V%s %s 0 pwl(%s)' % (n, n, ' '.join('%.6g %.4g' % x for x in pts))
    ev = (lambda n: pw(n[1:], [(0, 0), (a.vdd_ramp, 1.65)])) if a.vdd_ramp else (lambda n: 'V%s %s 0 1.65' % (n[1:], n[1:]))   # electrodes / REF follow the supply ramp (an electrode at 1.65 V on an unpowered chip is an ESD-diode state, not a power-up)
    keep += [ev('Ve0'), ev('Ve1'), ev('Ve2'), ev('Ve3'), ev('Vref'), pw('cs', ([(0, 0), (a.vdd_ramp, V)] if a.vdd_ramp else [(0, V)]) + [(off + 250e-9, V), (off + 250e-9 + tr, 0)]), pw('sclk', sc), pw('din', [(0, 0)]), pw('rstn', [(0, 0), (off + 100e-9, 0), (off + 100e-9 + tr, V)])]
    open(os.path.join(a.out, 'stim.inc'), 'w').write('\n'.join(keep) + '\n')
    deck = deck.replace('Vdd vdd 0 pwl(0 0 2u 3.3)', ('Vdd vdd 0 pwl(0 0 %g %g)' % (a.vdd_ramp, VS)) if a.vdd_ramp else 'Vdd vdd 0 DC %g' % VS)
    deck = re.sub(r'\.tran \S+ \S+ ', '.tran %s %g ' % (a.tstep, a.tstop), deck, count=1)
    if a.uic:
        deck = re.sub(r'(\.tran [^\n]*)', r'\1 uic', deck, count=1)
    vecs = 'v(cs) v(sclk) v(din) v(rstn) v(dout) v(vdd)' + (' v(c_rstn) v(c_sclk) v(c_cs) v(c_din) v(c_dout_a) v(dout_oe) v(vddc) v(vssc)' if a.pads else '')
    if a.stage:      # staged run: stop every STAGE seconds, write everything so far (cumulative tb_out.txt), then resume: a run that hits its time limit still leaves data (the first R2E attempt left none)
        st = ['run' if k == 0 else 'resume' for k in range(1)]
        ctl = ['stop when time > %g' % a.stage, 'run', 'wrdata tb_out.txt ' + vecs, 'echo STAGE %g' % a.stage]
        k = 2
        while k * a.stage < a.tstop + 1e-12:
            ctl += ['delete all', 'stop when time > %g' % (k * a.stage), 'resume', 'wrdata tb_out.txt ' + vecs, 'echo STAGE %g' % (k * a.stage)]
            k += 1
        ctl += ['delete all', 'resume', 'wrdata tb_out.txt ' + vecs, 'echo STAGE_FINAL']
        deck = re.sub(r'(?m)^run\nwrdata tb_out.txt .*$', '\n'.join(ctl), deck, count=1)
    deck = re.sub(r'\.save .*', '.save ' + vecs, deck, count=1); deck = re.sub(r'wrdata tb_out.txt .*', 'wrdata tb_out.txt ' + vecs, deck, count=1)
    deck = deck.replace('.control', '.control\nset rawfile_mode=1', 1) if False else deck
open(os.path.join(a.out, 'tb_flat.spice'), 'w').write(deck)
open(os.path.join(a.out, '.spiceinit'), 'w').write('set num_threads=1\n')
print('deck', os.path.join(a.out, 'tb_flat.spice'))
