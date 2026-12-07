#!/usr/bin/env python3
"""top_frame.py: the organizer's block frame of dbs_afe_top, derived from floorplan.json.

    python3 AFE/layout/scripts/top_frame.py            writes AFE/layout/top_frame.json
    python3 AFE/layout/scripts/top_frame.py --check    exit 1 if top_frame.json is not what this script would write

Organizer block (Revision 2, Decision 55a: the integrator's larger DEF AFE/review/sim/organizer/E02_A.def, 2026-12-04): 1110 x 1110 um (W x H); its 37 pin rectangles are identical to those of
E02_A20.def (905 x 1110 um, TA 2026-11-30 / 12-01, the 2026-12-01 submission). Every pin on the WEST or NORTH edge, one pad per SLOT, slots evenly spaced:
  west edge 11 slots (W12 .. W22), centre y = 42.5 + 100 k um;  north edge 9 slots (N01 .. N09), centre x = 67.5 + 100 k um;  slot width 75 um
  (positions read from the TA's slot drawing of block A20; pad NAMES per slot are free, the pad ORDER is ours).
The L3a layout (floorplan.json, 605 x 1110 um, "core frame") is UNROTATED and shifted east by CORE_X: block (x, y) = core (x + CORE_X, y).
The strip west of the core holds the fan-out of the 11 west pads to their slots; the pads keep their south-to-north order, so no two wires cross
(a pad with a lower source takes a column further west):
  - E[3], IPG[2], REC[2], E[2]: Metal5 stub -> track in the south pin ring -> west -> column -> slot (wires of 2 um)
  - VSS (Metal4, 20 um), the 22 digital / pad-control bits (Metal3, 0.56 um, 3.5 um apart inside their pad's slot), VDD (Metal5, 20 um)
The 9 north pads jog sideways on three Metal5 tracks of the north pin ring to their slots: E / REC / IPG of channels 0-1, REF (tapped at core y 1080),
and IPG[3] / REC[3], which leave the south ring to the east and rise in the strip east of the core.
Pad order = the padring convention (clockwise from the SW corner): up the west edge, then the north edge west to east.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LAY = os.path.normpath(os.path.join(HERE, '..'))
OUT = os.path.join(LAY, 'top_frame.json')

TOP_W, TOP_H = 1110.0, 1110.0
CORE_X = 150.0                                   # the core sits at block x 150 .. 755
W_SLOT0, N_SLOT0, SLOT_PITCH, SLOT_W = 42.5, 67.5, 100.0, 75.0
S_TRACK0, S_TRACK_PITCH = 4.5, 3.5               # south pin ring tracks (centre of a 2 um Metal5 wire)
N_TRACKS = [1090.0, 1095.0, 1100.0]              # north pin ring tracks
N_EAST = 2                                       # the 2 eastmost south pads (REC[3], IPG[3]) go east and up to the north edge
A_COL0, A_COL_PITCH = 20.0, 15.0                 # block x of the analog fan-out columns (Metal5)
D_COL0, D_COL_PITCH, D_BIT_PITCH = 20.0, 2.0, 3.5  # block x of the digital fan-out columns (Metal3); bit spacing inside a slot
SUP_COL = [75.0, 95.0]                           # block x of the VSS (Metal4) / VDD (Metal5) columns
REF_TAP_COREY, REF_X = 1080.0, 603.6             # REF Metal3 vertical (core x 604.25) tapped here; centre of its Metal5 riser
DEF = os.path.normpath(os.path.join(LAY, '..', 'review', 'sim', 'organizer', 'E02_A.def'))
# The organizer's pin DEF of block A20 (TA, 2026-12-01; copy of chip13/project_defs_2026-12-01/E02_A20.def of the padring repository): the PIN SHAPES are exactly its
# rectangles, all on Metal2, 1 um deep at the block edge (analog pad = 8 fingers of 2.54 um, supply pad = 6 fingers of about 10 um, digital / pad-control bit = 0.38 um).
# Every pad wire ends 1 um inside the edge on a via stack down to a Metal2 bus that joins the pad's fingers. Digital bits: horizontal pieces on Metal2, the columns on
# Metal3 (the DEF order of the bits inside a slot is not the order in which they leave the macro, so they must be able to cross).


def read_def():
    import re
    t = open(DEF).read()
    u = float(re.search(r'UNITS DISTANCE MICRONS (\d+)', t).group(1))
    die = [int(v) / u for v in re.search(r'DIEAREA \( (\d+) (\d+) \) \( (\d+) (\d+) \)', t).groups()]
    assert die == [0.0, 0.0, TOP_W, TOP_H], die
    out = {}
    for nm, body in re.findall(r'- (\S+) \+ NET \S+ \+ DIRECTION \S+ \+ USE \S+(.*?)\+ FIXED \( 0 0 \) N ;', t, re.S):
        assert set(re.findall(r'LAYER (\S+)', body)) == {'Metal2'}, nm
        rects = sorted([round(int(v) / u, 4) for v in m] for m in re.findall(r'\( (\d+) (\d+) \) \( (\d+) (\d+) \)', body))
        side = 'W' if all(r[0] == 0.0 and r[2] == 1.0 for r in rects) else 'N' if all(r[3] == TOP_H and r[1] == TOP_H - 1.0 for r in rects) else None
        assert side, (nm, rects)
        out[nm] = dict(side=side, rects=rects)
    return out


def build():
    fp = json.load(open(os.path.join(LAY, 'floorplan.json')))
    cw, ch = float(fp['outline'][2]), float(fp['outline'][3])
    assert abs(ch - TOP_H) < 1e-6 and CORE_X + cw <= TOP_W
    src = {q['name']: q for q in fp['pins']}
    south = sorted([q for q in fp['pins'] if q['side'] == 'S'], key=lambda q: q['x'])
    north = sorted([q for q in fp['pins'] if q['side'] == 'N'], key=lambda q: q['x'])
    westp = sorted([q for q in fp['pins'] if q['side'] == 'W'], key=lambda q: q['y'])
    assert len(south) == 6 and len(north) == 6 and [q['name'] for q in fp['pins'] if q['side'] == 'E'] == ['REF']
    s_west, s_east = south[:len(south) - N_EAST], south[len(south) - N_EAST:]
    pins, fan = [], {}

    def pin(name, side, x, y, layer, w):
        pins.append(dict(name=name, pad=src[name]['pad'], side=side, x=round(x, 3), y=round(y, 3), layer=layer, w=w, core_side=src[name]['side']))

    # ---- west edge: pads in south-to-north source order -> slots 0 .. 10
    wpads = []                                    # (pad, [bits])
    analog = [dict(name=q['name'], stub_x=q['x'], track_y=round(S_TRACK0 + S_TRACK_PITCH * (len(s_west) - 1 - i), 3)) for i, q in enumerate(s_west)]
    analog.sort(key=lambda a: a['track_y'])
    for a in analog:
        wpads.append((src[a['name']]['pad'], [a['name']]))
    for q in westp:
        if not wpads or wpads[-1][0] != q['pad']:
            wpads.append((q['pad'], []))
        wpads[-1][1].append(q['name'])
    assert len(wpads) == 11, [p for p, _ in wpads]
    slot_y = {p: W_SLOT0 + SLOT_PITCH * k for k, (p, _) in enumerate(wpads)}
    fan['west_analog'] = []
    for j, a in enumerate(analog):
        a.update(col_x=A_COL0 + A_COL_PITCH * j, slot_y=slot_y[src[a['name']]['pad']])
        fan['west_analog'].append(a)
        pin(a['name'], 'W', 0.0, a['slot_y'], 'Metal5', 2.0)
    fan['west_digital'], fan['west_supply'] = [], []
    j = 0
    for pad, bits in wpads[len(analog):]:
        if pad in ('VDD', 'VSS'):
            q = src[pad]
            fan['west_supply'].append(dict(name=pad, src_y=q['y'], col=SUP_COL, slot_y=slot_y[pad], layer=q['layer']))
            pin(pad, 'W', 0.0, slot_y[pad], q['layer'], 20.0)
            continue
        for b, nm in enumerate(bits):
            ty = round(slot_y[pad] + D_BIT_PITCH * (b - (len(bits) - 1) / 2.0), 3)
            fan['west_digital'].append(dict(name=nm, src_y=src[nm]['y'], col_x=D_COL0 + D_COL_PITCH * j, slot_y=ty))
            pin(nm, 'W', 0.0, ty, 'Metal3', 0.56)
            j += 1
    assert D_COL0 + D_COL_PITCH * j < SUP_COL[0] - 5 and SUP_COL[1] < CORE_X - 20

    # ---- north edge: 6 channel pads, REF, then the 2 east-going south pads -> slots 0 .. 8
    nsrc = [(q['name'], q['x'] + CORE_X) for q in north] + [('REF', REF_X + CORE_X)]
    fan['north'] = []
    # track per wire: wire = stub (source x, from the corridor up to its track) + horizontal (on its track) + riser (slot x, from its track to the edge).
    # No crossing: a horizontal that passes another wire's STUB must lie above that wire's track; one that passes another wire's RISER must lie below it;
    # two horizontals on one track must not overlap. Exhaustive search, fewest tracks first.
    import itertools
    span = [(min(sx, N_SLOT0 + SLOT_PITCH * k) - 3.0, max(sx, N_SLOT0 + SLOT_PITCH * k) + 3.0) for k, (nm, sx) in enumerate(nsrc)]
    slotx = [N_SLOT0 + SLOT_PITCH * k for k in range(len(nsrc))]

    def legal(tr):
        for a in range(len(nsrc)):
            for b_ in range(len(nsrc)):
                if a == b_:
                    continue
                lo, hi = span[b_]
                if lo < nsrc[a][1] < hi and not tr[b_] > tr[a]:
                    return False
                if lo < slotx[a] < hi and not tr[b_] < tr[a]:
                    return False
                if tr[a] == tr[b_] and span[a][0] < span[b_][1] and span[b_][0] < span[a][1]:
                    return False
        return True
    best = None
    for tr in itertools.product(range(len(N_TRACKS)), repeat=len(nsrc)):
        if legal(tr) and (best is None or (max(tr), sum(tr)) < (max(best), sum(best))):
            best = tr
    assert best is not None, 'no crossing-free track assignment for the north jogs'
    for k, (nm, sx) in enumerate(nsrc):
        d = dict(name=nm, stub_x=round(sx - CORE_X, 3), track_y=N_TRACKS[best[k]], slot_x=slotx[k])
        if nm == 'REF':
            d['core_tap'] = [604.25, REF_TAP_COREY]
        fan['north'].append(d)
        pin(nm, 'N', slotx[k], TOP_H, 'Metal5', 2.0)
    fan['east'] = []
    for i, q in enumerate(s_east):                 # west to east: the westmost takes the LOWEST south track and the EASTMOST slot (it passes under the others)
        tx = N_SLOT0 + SLOT_PITCH * (len(nsrc) + len(s_east) - 1 - i)
        assert tx - CORE_X > cw + 10.0
        fan['east'].append(dict(name=q['name'], stub_x=q['x'], track_y=round(S_TRACK0 + S_TRACK_PITCH * i, 3), slot_x=tx))
        pin(q['name'], 'N', tx, TOP_H, 'Metal5', 2.0)
    # ---- the pin shapes: the organizer DEF (Metal2). The slots above only decide which wire goes where; the DEF decides the shapes.
    dp = read_def()
    assert sorted(dp) == sorted(src), sorted(set(dp) ^ set(src))
    side_of = {p['name']: p['side'] for p in pins}
    slot_of = {p['name']: (p['y'] if p['side'] == 'W' else p['x']) for p in pins}
    assert all(dp[n]['side'] == side_of[n] for n in dp), [n for n in dp if dp[n]['side'] != side_of[n]]
    for grp in ('west_analog', 'west_supply', 'north', 'east'):
        for r in fan[grp]:
            rc = dp[r['name']]['rects']
            ax = (1, 3) if dp[r['name']]['side'] == 'W' else (0, 2)
            lo, hi = min(q[ax[0]] for q in rc), max(q[ax[1]] for q in rc)
            c = r['slot_y'] if 'slot_y' in r else r['slot_x']
            assert lo + 12.0 <= c <= hi - 12.0, (r['name'], lo, c, hi)          # the wire lands on the bus that joins the fingers
            r.update(pin_rects=rc, bus=[lo, hi])
    dig = fan['west_digital']
    for r in dig:
        (x0, y0, x1, y1), = dp[r['name']]['rects']
        r.update(pin_rect=[x0, y0, x1, y1], pin_y=round((y0 + y1) / 2.0, 4), pin_w=round(y1 - y0, 4))
        del r['slot_y']
    # Metal2 of the digital fan-out: source piece (y = src_y, from the column east to the core) and pin piece (y = pin_y, from the edge east to the column).
    # A pin piece and a source piece of two bits that are closer than a spacing in y must not overlap in x; two pin pieces must be a spacing apart.
    for a in dig:
        for b_ in dig:
            if a is b_:
                continue
            if abs(a['pin_y'] - b_['src_y']) < a['pin_w'] / 2.0 + 0.28 + 0.30:
                assert a['col_x'] + 1.0 < b_['col_x'], (a['name'], b_['name'])
            assert abs(a['pin_y'] - b_['pin_y']) >= (a['pin_w'] + b_['pin_w']) / 2.0 + 0.28, (a['name'], b_['name'])
    pins = []
    for q in fp['pins']:
        d = dp[q['name']]
        rc = d['rects'][len(d['rects']) // 2]                                   # the label sits on this finger
        x, y = ((0.0, round((rc[1] + rc[3]) / 2.0, 4)) if d['side'] == 'W' else (round((rc[0] + rc[2]) / 2.0, 4), TOP_H))
        cpad = slot_y[q['pad']] if d['side'] == 'W' else [slot_of[n] for n in slot_of if src[n]['pad'] == q['pad']][0]
        assert abs((y if d['side'] == 'W' else x) - cpad) <= SLOT_W / 2.0 + 3.0, q['name']      # every DEF pin lies in the slot of its pad
        pins.append(dict(name=q['name'], pad=q['pad'], side=d['side'], x=x, y=y, layer='Metal2', rects=d['rects'], core_side=q['side']))
    order = sorted(pins, key=lambda p: (p['side'] != 'W', min(r[1] for r in p['rects']) if p['side'] == 'W' else min(r[0] for r in p['rects'])))
    pads = []
    for p in order:
        if p['pad'] not in [d['pad'] for d in pads]:
            k = len(pads)
            pads.append(dict(n=k + 1, pad=p['pad'], side=p['side'], slot=('W%d' % (12 + k)) if p['side'] == 'W' else 'N%02d' % (k - 10),
                             centre=(W_SLOT0 + SLOT_PITCH * k) if p['side'] == 'W' else N_SLOT0 + SLOT_PITCH * (k - 11)))
    assert len(pads) == 20
    return {
        '_about': 'GENERATED by AFE/layout/scripts/top_frame.py from floorplan.json; do not edit by hand. Organizer block %g x %g um (W x H): the core (floorplan.json, %g x %g um) '
                  'unrotated at block x = %g; all pins on the W / N edges, one pad per evenly spaced slot (west centre y = %g + %g k, north centre x = %g + %g k, slot %g um); '
                  'pads numbered clockwise from the SW corner. The frame is that of the organizer DEF AFE/review/sim/organizer/E02_A.def (Decision 55a); PIN SHAPES = its Metal2 rectangles, which are identical to those of E02_A20.def (905 x 1110 um, the 2026-12-01 submission). pins / slots / rects in block coordinates, stub_x / src_y / core_tap in core coordinates.' % (
                      TOP_W, TOP_H, cw, ch, CORE_X, W_SLOT0, SLOT_PITCH, N_SLOT0, SLOT_PITCH, SLOT_W),
        'core_outline': fp['outline'],
        'core_trans': {'shift': [CORE_X, 0.0]},
        'outline': [0.0, 0.0, TOP_W, TOP_H],
        'slot_um': SLOT_W,
        'pin_def': os.path.relpath(DEF, os.path.normpath(os.path.join(LAY, '..', '..'))),
        'pins': pins,
        'fanout': fan,
        'pads': pads,
    }


def main():
    d = build()
    txt = json.dumps(d, indent=1) + '\n'
    if '--check' in sys.argv:
        same = os.path.exists(OUT) and open(OUT).read() == txt
        print('top_frame.json', 'up to date' if same else 'DIFFERS from top_frame.py build: run python3 AFE/layout/scripts/top_frame.py')
        return 0 if same else 1
    open(OUT, 'w').write(txt)
    print('wrote %s: outline %g x %g um, core at x = %g, %d pin bits' % (os.path.relpath(OUT), d['outline'][2], d['outline'][3], CORE_X, len(d['pins'])))
    for p in d['pads']:
        print('  pad %2d  %-4s centre %6.1f  %s' % (p['n'], p['slot'], p['centre'], p['pad']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
