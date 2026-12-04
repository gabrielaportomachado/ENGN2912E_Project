#!/usr/bin/env python3
"""R2A item 3: decap inventory of the submitted top AFE/layout/top/dbs_afe_top.gds (905 x 1110 um block, core at x = 150) and AFE/layout/lvs/dbs_afe_top.spice, and the free area of the
1110 x 1110 um frame of AFE/review/sim/organizer/E02_A.def with the core kept at x = 150 (the layout unchanged, the frame only wider by 205 um to the east).
Rail of each cap_nmos unit: from its position, with the rules of AFE/layout/top/mk_top.py (L3a report section 7 item 2): west bank (x 153.37) and the two east-most corridor units of each
corridor -> ADC-main VDD; Cref units (4 under the Cref plate of every adc_ch) and the 16 spare-region units east of the channels -> analog VDD; the other corridor units -> vdd_dac.
Free area: every drawn shape of the block (all drawing layers; labels, the PR boundary and marker layers excluded) grown by CLR um is blocked, the frame edge keeps EDGE um; units of
22.16 x 22.41 um (the drawn unit: pcell + tap strip) on the as-built 24 x 24 um pitch, greedy fill per region with the best lattice offset.  Only variant A is used: the wires
in the east strip are the IPG[3] / REC[3] Metal5 risers (REC = amplifier input), and no unit may sit under a sensitive wire (Decision 55c, R2C prompt).
Strap resistance (ESTIMATE, ACCEPT.md P-1 sheet values: Metal5 0.04 ohm/sq): from the east end of the nearest ADC-main Metal5 strap (corridor straps, found in the GDS: 8 um wide, ending at
block x 595) to the centroid of a bank, Manhattan, for a Metal5 strap of 8 / 20 um width.
usage: python3 r2a_decap.py   -> AFE/layout/sim/r2a/decap.log, decap.json"""
import os, sys, json, collections, numpy as np
import klayout.db as k
H = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(H, '..', '..', '..', '..'))
GDS = os.path.join(REPO, 'AFE/layout/top/dbs_afe_top.gds'); LVS = os.path.join(REPO, 'AFE/layout/lvs/dbs_afe_top.spice'); DEF = os.path.join(REPO, 'AFE/review/sim/organizer/E02_A.def')
OUT = os.path.join(REPO, 'AFE/layout/sim/r2a')
CU = 1.593e-12; UW, UH = 22.16, 22.41; PX = PY = 24.0; CLR = 2.0; EDGE = 2.0; G = 0.25; M5 = 0.04
lines = []
def P(s): print(s); lines.append(s)

ly = k.Layout(); ly.read(GDS); top = ly.top_cell(); bb = top.dbbox()
dw = [l for l in open(DEF) if l.startswith('DIEAREA')][0].split(); units = 200.0
FW, FH = float(dw[6]) / units, float(dw[7]) / units
P('# R2A decap inventory: %s (top %s, %.1f x %.1f um), frame from %s: %.1f x %.1f um, core kept at x = 150' % (os.path.relpath(GDS, REPO), top.name, bb.width(), bb.height(), os.path.relpath(DEF, REPO), FW, FH))
# ---- 1. inventory
U = []
for inst in top.each_inst():
    if inst.cell.name == 'cap_nmos':
        b = inst.dbbox(); U.append((b.left, b.bottom, b.right, b.top))
def rail(u):
    x, y = u[0], u[1]
    if abs(x - 153.37) < 0.5: return 'ADC-main VDD (west bank)'
    if abs(y - 488.46) < 0.5 or abs(y - 599.62) < 0.5: return 'ADC-main VDD (corridor east end)' if x > 530 else 'vdd_dac (corridors)'
    if x < 640: return 'analog VDD (Cref, under the Cref plate)'
    return 'analog VDD (spare regions east of the channels)'
cnt = collections.Counter(rail(u) for u in U); tot = collections.Counter()
P('| rail / group | units | pF (1.593 pF/unit, PDK 400 um2 x 3.983 fF/um2 at 3.3 V) | um2 drawn (22.16 x 22.41 um/unit) | um2 cap area (20 x 20 um) |')
P('|---|---|---|---|---|')
for g in sorted(cnt):
    n = cnt[g]; r = g.split(' (')[0]; tot[r] += n
    P('| %s | %d | %.1f | %.0f | %.0f |' % (g, n, n * CU * 1e12, n * UW * UH, n * 400))
for r in sorted(tot):
    n = tot[r]; P('| **%s total** | %d | %.1f | %.0f | %.0f |' % (r, n, n * CU * 1e12, n * UW * UH, n * 400))
lv = [l.split() for l in open(LVS) if 'cap_nmos' in l.lower()]
for l in lv:
    m = [int(x.split('=')[1]) for x in l if x.startswith('m=')][0]
    P('LVS netlist %s: %s %s m=%d -> %.1f pF (LVS cannot tell ADC-main from analog VDD: one net VDD)' % (os.path.relpath(LVS, REPO), l[0], l[1], m, m * CU * 1e12))
# ---- 2. ADC-main straps (Metal5, 8 um high, x 153 .. 595)
m5 = ly.find_layer(81, 0); straps = []
for sh in top.shapes(m5).each():
    b = sh.dbbox()
    if abs(b.height() - 8.0) < 0.05 and b.left < 160 and b.right > 590 and b.right < 600: straps.append(b)
for b in straps: P('ADC-main strap Metal5: x %.1f .. %.1f, y %.2f .. %.2f (8 um)' % (b.left, b.right, b.bottom, b.top))
# ---- 3. occupancy raster of the frame
skip = {(0, 0), (63, 63)}
def raster(maxlayer_ok):
    nx, ny = int(FW / G), int(FH / G); occ = np.zeros((ny, nx), bool)
    for li in ly.layer_indexes():
        inf = ly.get_info(li)
        if (inf.layer, inf.datatype) in skip or inf.datatype == 10 or inf.layer in (117, 166, 204, 110, 112, 5): continue      # labels, boundary, markers
        if maxlayer_ok and inf.layer in (42, 40, 46, 41, 81): continue                                                            # variant B: Metal3, Via3, Metal4, Via4, Metal5 may pass over
        r = k.Region(top.begin_shapes_rec(li)).merged().decompose_trapezoids_to_region()       # pieces, not the bbox of a merged (L-shaped) polygon
        for p in r.each():
            b = p.bbox(); x1, y1, x2, y2 = [v * ly.dbu for v in (b.left, b.bottom, b.right, b.top)]
            i1, i2 = max(0, int((x1 - CLR) / G)), min(nx, int(np.ceil((x2 + CLR) / G))); j1, j2 = max(0, int((y1 - CLR) / G)), min(ny, int(np.ceil((y2 + CLR) / G)))
            occ[j1:j2, i1:i2] = True
    e = int(EDGE / G); occ[:e, :] = occ[-e:, :] = True; occ[:, :e] = occ[:, -e:] = True
    return occ
def fill(occ, xr):
    """greedy fill of the x range xr with UW x UH units on the PX x PY lattice, best of 24 x 24 offsets (1 um steps); returns list of (x, y)"""
    S = np.pad(occ.astype(np.int32), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    w, h = int(np.ceil(UW / G)), int(np.ceil(UH / G))
    def free(x, y):
        i, j = int(x / G), int(y / G)
        if i + w > occ.shape[1] or j + h > occ.shape[0]: return False
        return S[j + h, i + w] - S[j, i + w] - S[j + h, i] + S[j, i] == 0
    best = []
    for ox in range(24):
        for oy in range(24):
            pl = [(x, y) for x in np.arange(xr[0] + ox, xr[1] - UW, PX) for y in np.arange(oy, FH - UH, PY) if free(x, y)]
            if len(pl) > len(best): best = pl
    return best
res = {}
for var, ok in (('A (nothing drawn above or below)', False),):
    occ = raster(ok)
    for name, xr in (('existing east strip x 755 .. 905 (east of the core, inside the 12-01 block)', (755.0, 905.0)), ('new strip x 905 .. 1110 (E02_A.def widening)', (905.0, FW)),
                     ('east of the core, x 755 .. 1110 in one fill', (755.0, FW)), ('inside the core x 150 .. 755 (pockets)', (150.0, 755.0)), ('west fan-out strip x 0 .. 150', (0.0, 150.0))):
        pl = fill(occ, xr); n = len(pl); key = '%s | %s' % (var, name)
        if n:
            xs = np.array([p[0] + UW / 2 for p in pl]); ys = np.array([p[1] + UH / 2 for p in pl])
            d = [min(abs(xs.mean() - 595.0) + abs(ys.mean() - (b.bottom + 4.0)) for b in straps)] if straps else [float('nan')]
            Rd = {w: M5 * d[0] / w for w in (8.0, 20.0)}
            P('%s: %d units = %.1f pF, %.0f um2; x %.0f..%.0f, y %.0f..%.0f; bank centroid (%.0f, %.0f) um; to the east end of the nearest ADC-main strap (x 595) %.0f um Manhattan -> '
              'Metal5 strap 8 um %.2f ohm, 20 um %.2f ohm (ESTIMATE, 0.04 ohm/sq)' % (key, n, n * CU * 1e12, n * UW * UH, xs.min() - UW / 2, xs.max() + UW / 2, ys.min() - UH / 2, ys.max() + UH / 2,
                                                                                    xs.mean(), ys.mean(), d[0], Rd[8.0], Rd[20.0]))
        else:
            P('%s: 0 units' % key)
        if n and xr[0] < 755.0:
            cb = [inst.dbbox() for inst in top.each_inst() if inst.cell.name != 'cap_nmos']
            ins = sum(1 for x, y in pl if any(b.left <= x + UW / 2 <= b.right and b.bottom <= y + UH / 2 <= b.top for b in cb))
            P('   of these %d: %d inside the outline of a cell (afe_ch / afe_dig / bias_genc: empty space of a cell, next to its devices) and %d outside every cell (between the pad fan-out / ring wires): '
              'NOT counted as available (sensitive neighbours; only the east area is proposed)' % (n, ins, n - ins))
        res[key] = dict(units=n, pF=n * CU * 1e12, um2=n * UW * UH, pos=[(round(a, 2), round(b, 2)) for a, b in pl])
    fa = (~occ[:, int(755 / G):]).sum() * G * G; fb = (~occ[:, int(905 / G):]).sum() * G * G
    P('variant %s: free area (after the %.0f um clearance) east of the core x >= 755: %.0f um2; x >= 905: %.0f um2' % (var[0], CLR, fa, fb))
# obstacles on the ADC-main strap path east of the strap ends (x 595 .. 905) at the strap heights, per metal
for L, nm in ((81, 'Metal5'), (46, 'Metal4')):
    li = ly.find_layer(L, 0)
    for b in straps:
        bx = k.DBox(595.0, b.bottom, 905.0, b.top).to_itype(ly.dbu); r = (k.Region(top.begin_shapes_rec_overlapping(li, bx)) & k.Region(bx)).merged()
        P('strap path y %.2f..%.2f, x 595..905, %s shapes: %s' % (b.bottom, b.top, nm, ', '.join('x %.1f..%.1f' % (p.bbox().left * ly.dbu, p.bbox().right * ly.dbu) for p in sorted(r.each(), key=lambda p: p.bbox().left))))
json.dump(dict(inventory={g: cnt[g] for g in cnt}, rails={r: tot[r] for r in tot}, unit_pF=CU * 1e12, unit_um=[UW, UH], frame=[FW, FH], straps=[[b.left, b.bottom, b.right, b.top] for b in straps], fill=res),
          open(os.path.join(OUT, 'decap.json'), 'w'), indent=1)
open(os.path.join(OUT, 'decap.log'), 'w').write('\n'.join(lines) + '\n')
