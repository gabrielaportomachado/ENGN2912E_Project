#!/usr/bin/env python3
"""top_frame.py: the organizer's block frame of dbs_afe_top, derived from floorplan.json.

    python3 AFE/layout/scripts/top_frame.py            writes AFE/layout/top_frame.json
    python3 AFE/layout/scripts/top_frame.py --check    exit 1 if top_frame.json is not what this script would write

Organizer block (TA, 2026-11-30 / 12-01): 905 x 1110 um (W x H), every pin on the WEST or NORTH edge, one pad per SLOT, slots evenly spaced:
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

TOP_W, TOP_H = 905.0, 1110.0
CORE_X = 150.0                                   # the core sits at block x 150 .. 755
W_SLOT0, N_SLOT0, SLOT_PITCH, SLOT_W = 42.5, 67.5, 100.0, 75.0
S_TRACK0, S_TRACK_PITCH = 4.5, 3.5               # south pin ring tracks (centre of a 2 um Metal5 wire)
N_TRACKS = [1090.0, 1095.0, 1100.0]              # north pin ring tracks
N_EAST = 2                                       # the 2 eastmost south pads (REC[3], IPG[3]) go east and up to the north edge
A_COL0, A_COL_PITCH = 20.0, 15.0                 # block x of the analog fan-out columns (Metal5)
D_COL0, D_COL_PITCH, D_BIT_PITCH = 20.0, 2.0, 3.5  # block x of the digital fan-out columns (Metal3); bit spacing inside a slot
SUP_COL = [75.0, 95.0]                           # block x of the VSS (Metal4) / VDD (Metal5) columns
REF_TAP_COREY, REF_X = 1080.0, 603.6             # REF Metal3 vertical (core x 604.25) tapped here; centre of its Metal5 riser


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
            assert ty > src[nm]['y'], nm       # every bit moves north: the no-crossing rule below assumes it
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
    assert len(pins) == len(fp['pins']) and all(p['side'] in ('W', 'N') for p in pins)
    order = sorted([p for p in pins if p['side'] == 'W'], key=lambda p: p['y']) + sorted([p for p in pins if p['side'] == 'N'], key=lambda p: p['x'])
    pads = []
    for p in order:
        if p['pad'] not in [d['pad'] for d in pads]:
            k = len(pads)
            pads.append(dict(n=k + 1, pad=p['pad'], side=p['side'], slot=('W%d' % (12 + k)) if p['side'] == 'W' else 'N%02d' % (k - 10),
                             centre=(W_SLOT0 + SLOT_PITCH * k) if p['side'] == 'W' else N_SLOT0 + SLOT_PITCH * (k - 11)))
    for p in pins:                                 # every pin bit inside its pad's slot
        c = [d['centre'] for d in pads if d['pad'] == p['pad']][0]
        assert abs((p['y'] if p['side'] == 'W' else p['x']) - c) <= SLOT_W / 2.0 - 5.0, p
    return {
        '_about': 'GENERATED by AFE/layout/scripts/top_frame.py from floorplan.json; do not edit by hand. Organizer block %g x %g um (W x H): the core (floorplan.json, %g x %g um) '
                  'unrotated at block x = %g; all pins on the W / N edges, one pad per evenly spaced slot (west centre y = %g + %g k, north centre x = %g + %g k, slot %g um); '
                  'pads numbered clockwise from the SW corner. pins / slots in block coordinates, stub_x / src_y / core_tap in core coordinates.' % (
                      TOP_W, TOP_H, cw, ch, CORE_X, W_SLOT0, SLOT_PITCH, N_SLOT0, SLOT_PITCH, SLOT_W),
        'core_outline': fp['outline'],
        'core_trans': {'shift': [CORE_X, 0.0]},
        'outline': [0.0, 0.0, TOP_W, TOP_H],
        'slot_um': SLOT_W,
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
