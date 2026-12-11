#!/usr/bin/env python3
"""mk_pad_models.py (REVIEW.md R13): writes the REC pad models pad_<end>[_rs<R>].spice next to this script.
  end   open  = external end of the bond wire open (the board rule 'high-impedance probe only')
        probe = 10 pF / 10 MOhm scope probe at the external end
  _rs10k / _rs100k = the what-if of R13 item 4: a series resistor between the amplifier input rec and the pad (not part of any design)
Every file defines `.subckt recpad rec vdd vss` (rec = amplifier input, vdd / vss = the chip rails = pad DVDD / DVSS)."""
import os

HDR = '''* REC pad model for REVIEW.md R13 / Decision 53 (AFE/layout/sim/recpad/models/mk_pad_models.py writes this file; do not edit by hand).
* The cell of the PDK IO library on a REC pad: gf180mcu_fd_io__asig_5p0 (gf180mcu_fd_io.spice, copied verbatim below): ESD diodes ASIG5V -> DVDD (diode_pd2nw_06v0, m=4 x 150 um2),
* DVSS -> ASIG5V (diode_nd2ps_06v0, m=4 x 150 um2), a power clamp diode DVDD / DVSS (D0) and the supply decap cap_nmos_06v0 (X1, 36 x 15 x 15 um). It has NO series resistor.
* Pad supplies DVDD = chip VDD, DVSS = VSS (the chip rails; the core pins VDD / VSS of the cell are unused inside the cell).
* Outside the cell: bond wire 2 nH + 0.25 ohm, package / board 2 pF on the board side, external end {END}.
{RS_NOTE}.SUBCKT gf180mcu_fd_io__asig_5p0 ASIG5V DVDD DVSS VDD VSS
D0 DVSS DVDD diode_nd2ps_06v0 m=4.0 area=40e-12 pj=82e-6
X1 DVDD DVSS cap_nmos_06v0 m=36.0 c_length=15e-6 c_width=15e-6
D2 DVSS ASIG5V diode_nd2ps_06v0 m=4.0 area=150e-12 pj=106e-6
D3 ASIG5V DVDD diode_pd2nw_06v0 m=4.0 area=150e-12 pj=106e-6
.ENDS

.subckt recpad rec vdd vss
{RS}Xasig pad vdd vss vdd vss gf180mcu_fd_io__asig_5p0
Lbond pad pw 2n
Rbond pw pb 0.25
Cpkg pb 0 2p
{PROBE}.ends
'''
ENDS = {'open': ('OPEN (high-impedance probe only)', ''), 'probe': ('a 10 pF / 10 MOhm scope probe', 'Cprobe pb 0 10p\nRprobe pb 0 10Meg\n')}

here = os.path.dirname(os.path.abspath(__file__))
for k, (end, probe) in ENDS.items():
    for rs in (None, '10k', '100k'):
        t = HDR.replace('{END}', end).replace('{PROBE}', probe)
        if rs:
            t = t.replace('{RS_NOTE}', '* WHAT-IF (R13 item 4): series resistor %s ohm (high-resistance poly) between the amplifier input rec and the pad; not part of any design.\n' % rs)
            t = t.replace('{RS}', 'Rser rec pad %s\n' % rs)
        else:
            t = t.replace('{RS_NOTE}', '').replace('{RS}', 'Rser rec pad 1m\n')
        open(os.path.join(here, 'pad_%s%s.spice' % (k, '' if rs is None else '_rs' + rs)), 'w').write(t)

# validation model (not a pad): the same wiring without the PDK cell, only the 2 pF + 2.9 pF-equivalent capacitor; used to check lptb.rec_patch's own noise integral against ngspice's onoise_total
open(os.path.join(here, 'pad_check_nodiodes.spice'), 'w').write('* VALIDATION model of R13 (no diodes): 2.87 pF to ground on rec; see AFE/layout/sim/recpad/noise_check.md\n.subckt recpad rec vdd vss\nCcheck rec 0 2.87p\n.ends\n')

# CONTROL models for the reset family (R13 report section 4): a 1 fF capacitor (numerical-sensitivity floor of the long reset transients) and the capacitance of the pad without diodes
open(os.path.join(here, 'pad_ctl_1f.spice'), 'w').write('* CONTROL model of R13: 1 fF on rec = the smallest possible change of the circuit (how much do the long reset transients move by themselves)\n.subckt recpad rec vdd vss\nCctl rec 0 1f\n.ends\n')

# WHAT-IF models for the 10 MOhm probe finding (R13 item 4): a higher-impedance DC probe, an AC-coupled probe (100 nF in series with the 10 MOhm / 10 pF)
for name, probe, note in (('pad_probe_100M', 'Cprobe pb 0 10p\nRprobe pb 0 100Meg\n', 'probe 10 pF / 100 MOhm'), ('pad_probe_1G', 'Cprobe pb 0 10p\nRprobe pb 0 1G\n', 'probe 10 pF / 1 GOhm'),
                          ('pad_probe_ac', 'Cac pb pq 100n\nCprobe pq 0 10p\nRprobe pq 0 10Meg\n', 'AC-coupled probe: 100 nF in series with 10 pF / 10 MOhm')):
    t = open(os.path.join(here, 'pad_open.spice')).read().replace('external end OPEN (high-impedance probe only)', 'external end: ' + note).replace('.ends\n', probe + '.ends\n')
    open(os.path.join(here, name + '.spice'), 'w').write(t)

# WHAT-IF DC leakage (the PDK model leaks only ~1-2 pA at ff 85 C; a real pad / board / ESD structure can leak much more): a constant current from VDD into rec (the direction of the P+/Nwell reverse leakage)
for n in ('1n', '10n'):
    t = open(os.path.join(here, 'pad_open.spice')).read().replace('.ends\n', 'Ileak vdd rec DC %s\n.ends\n' % n)
    open(os.path.join(here, 'pad_leak_%s.spice' % n), 'w').write(t.replace('Outside the cell:', 'WHAT-IF %s DC leakage from VDD into rec added below. Outside the cell:' % n))


# ----------------------------------------------------------------------------------------------------------------------------------------------------
# REVIEW.md R23 (phase R2E): the pad cells of EVERY io_type of info.yaml, one file pads_io.spice (the PDK cells copied VERBATIM, one wrapper per pad type with the SAME external chain as R13:
# bond wire 2 nH + 0.25 ohm, 2 pF package / board).  Files above are untouched; this block only ADDS pads_io.spice.
#   apad   chip ext vdd vss                      io_type analog  (E, IPG, REF, REC)      cell gf180mcu_fd_io__asig_5p0 (no series resistor)
#   ipad_s ext chip pd pu vdd vss                io_type input_schmitt (RSTN, SCLK)      cell gf180mcu_fd_io__in_s   (PAD -> Y; PD / PU = the chip's <name>_PD / <name>_PU outputs)
#   ipad_c ext chip pd pu vdd vss                io_type input_cmos    (DIN, CS)         cell gf180mcu_fd_io__in_c
#   bipad  ext a oe ie pd pu cs sl p0 p1 y vdd vss   io_type bidirectional (DOUT)       cell gf180mcu_fd_io__bi_t   (A = DOUT_OUT, Y = DOUT_IN, the other 8 pins = the chip's DOUT_* control outputs)
#   pwrpads vext vssext vddc vssc                io_type power + ground                  cells gf180mcu_fd_io__dvdd + gf180mcu_fd_io__dvss, each behind its own bond wire
# The pad supplies of the cells are the chip rails (DVDD = VDD = chip VDD, DVSS = VSS = chip VSS): both rails are 3.3 V in this chip, as in R13.
PDK_IO = '/foss/pdks/gf180mcuD/libs.ref/gf180mcu_fd_io/spice/gf180mcu_fd_io.spice'


def pdk_cell(name):
    """the subckt block of the PDK IO library, verbatim (case-insensitive match of the .SUBCKT name)"""
    out, on = [], False
    for ln in open(PDK_IO).read().split('\n'):
        if not on and ln.lower().startswith('.subckt gf180mcu_fd_io__%s ' % name):
            on = True
        if on:
            out.append(ln)
            if ln.lower().startswith('.ends'):
                return '\n'.join(out) + '\n'
    raise SystemExit('cell %s not found in %s' % (name, PDK_IO))


def split_wide(block):
    """ngspice (this PDK's sm141064.ngspice) selects the BSIM4 bin with the TOTAL width w, not w / nf, and nfet_06v0 / pfet_06v0 end at w = 100 um: the clamp (nfet w = 4 mm, nf = 80) and the big pfets of
    the dvdd / dvss cells are 'could not find a valid modelname' errors as shipped.  Equivalent rewrite for exactly those devices (and no other line): w -> w / nf, m -> m * nf, nf -> 1, as / ad / ps / pd -> / nf.
    Returns (block, list of rewritten device names)."""
    import re
    out, done, cur = [], [], None
    def flush():
        nonlocal cur
        if cur is None:
            return
        ln = ' '.join(x.strip() if i == 0 else x[1:].strip() for i, x in enumerate(cur))
        t = ln.split()
        kv = {w.split('=')[0].lower(): w.split('=', 1)[1] for w in t if '=' in w}
        if len(t) > 5 and t[0][0].upper() in 'XM' and t[5].lower() in ('nfet_06v0', 'pfet_06v0') and float(kv.get('w', '0')) > 99e-6 and float(kv.get('nf', '1')) >= 1:
            nf = float(kv.get('nf', '1')); m = float(kv.get('m', '1'))
            def put(k, f):
                nonlocal ln
                ln = re.sub(r'(?i)\b%s=\S+' % k, '%s=%s' % (k, f), ln)
            put('w', '%.6g' % (float(kv['w']) / nf)); put('m', '%.6g' % (m * nf)); put('nf', '1')
            for k in ('as', 'ad', 'ps', 'pd'):
                if k in kv:
                    put(k, '%.6g' % (float(kv[k]) / nf))
            out.append('* REWRITTEN (w > 100 um bin limit of the ngspice model, equivalent: w/nf, m*nf, nf=1): ' + ' '.join(cur[0].split()[:6]))
            done.append(t[0])
            out.append(ln)
        else:
            out.extend(cur)
        cur = None
    for x in block.split('\n'):
        if x[:1] in ('X', 'M', 'x', 'm') and not x.startswith('.'):
            flush(); cur = [x]
        elif x.startswith('+') and cur is not None:
            cur.append(x)
        else:
            flush(); out.append(x)
    flush()
    return '\n'.join(out), done


IO_HDR = '''* PDK IO pad models for REVIEW.md R23 (AFE/layout/sim/recpad/models/mk_pad_models.py writes this file; do not edit by hand).
* Cells copied VERBATIM from %s: asig_5p0 (R13), in_s, in_c, bi_t, dvdd, dvss.  Contents (read from the cells below, not assumed):
*   asig_5p0 : ESD diodes ASIG5V->DVDD / DVSS->ASIG5V (m=4 x 150 um2), clamp diode DVDD/DVSS, MOS decap 36 x 15 x 15 um; NO series resistor.
*   in_s/in_c: PAD input stage with 14 ppolyf_u resistors, 13+1 ESD diodes, 83+83 06v0 MOSFETs (+8+8 dss), 2 MOS decaps; PD / PU pull options; output Y.
*   bi_t     : the same plus the output driver (A, OE, IE, CS, SL, PDRV0/1); output through PAD.
*   dvdd/dvss: supply pad cells: power clamp (nfet_06v0 W = 4 mm, RC-triggered through 11 x 30 kohm ppolyf_u), MOS decap, clamp diode.
* External chain of every wrapper, as in R13: bond wire 2 nH + 0.25 ohm (ASSUMED values, the organizer gives none) and 2 pF of package / board on the board side.
''' % PDK_IO
IO_WRAP = '''
.subckt apad chip ext vdd vss
Xasig chip vdd vss vdd vss gf180mcu_fd_io__asig_5p0
Lbond chip pw 2n
Rbond pw ext 0.25
Cpkg ext 0 2p
.ends

.subckt ipad_s ext chip pd pu vdd vss
Xin vdd vss pad pd pu vdd vss chip gf180mcu_fd_io__in_s
Lbond pad pw 2n
Rbond pw ext 0.25
Cpkg ext 0 2p
.ends

.subckt ipad_c ext chip pd pu vdd vss
Xin vdd vss pad pd pu vdd vss chip gf180mcu_fd_io__in_c
Lbond pad pw 2n
Rbond pw ext 0.25
Cpkg ext 0 2p
.ends

.subckt bipad ext a oe ie pd pu cs sl p0 p1 y vdd vss
Xbi a cs vdd vss ie oe pad pd p0 p1 pu sl vdd vss y gf180mcu_fd_io__bi_t
Lbond pad pw 2n
Rbond pw ext 0.25
Cpkg ext 0 2p
.ends

* supply pads: board end (vext / vssext) -> bond wire -> pad cell on the chip rail (vddc / vssc); the dvdd cell sits on the VDD wire, the dvss cell on the VSS wire.
.subckt pwrpads vext vssext vddc vssc
Xdvdd vddc vssc vssc gf180mcu_fd_io__dvdd
Xdvss vddc vssc vddc gf180mcu_fd_io__dvss
Lbv vext pwv 2n
Rbv pwv vddc 0.25
Lbg vssext pwg 2n
Rbg pwg vssc 0.25
* 1 pF per supply pad to board ground (common rule 8; the same Cpad of the abstract model of x2lib.supply, also what keeps the island nodes of the chip tied to ground at tiny time steps)
Cpv vddc 0 1p
Cpg vssc 0 1p
.ends
'''
_cells, _rw = [], {}
for _c in ('asig_5p0', 'in_s', 'in_c', 'bi_t', 'dvdd', 'dvss'):
    _b, _d = split_wide(pdk_cell(_c)); _cells.append(_b); _rw[_c] = _d
IO_HDR += '*   VERBATIM except the devices rewritten by split_wide() (each marked "* REWRITTEN" in place): %s\n' % '; '.join('%s: %s' % (k, ' '.join(v)) for k, v in _rw.items() if v)
open(os.path.join(here, 'pads_io.spice'), 'w').write(IO_HDR + '\n'.join(_cells) + IO_WRAP)
print('pads_io.spice: rewritten devices', _rw)
