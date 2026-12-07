#!/usr/bin/env python3
"""check_def_pins.py: the pins of a GDS against the organizer's pin DEF (rectangle by rectangle). Reads only the GDS and the DEF, nothing of our own frame files.

    python3 AFE/layout/scripts/check_def_pins.py [gds] [def]        defaults: gds/dbs_afe_top.gds, AFE/review/sim/organizer/E02_A.def (Revision 2, Decision 55a; E02_A20.def = the 2026-12-01 frame, same pin rectangles)

1. the GDS bounding box = the DEF DIEAREA
2. every DEF pin rectangle is completely covered by drawn metal of the DEF layer (Metal2)
3. on the pin edges (the 1 um deep strips the DEF rectangles lie in) the Metal2 of the GDS is EXACTLY the DEF rectangles (nothing more, nothing less)
4. no other metal layer inside those strips, and no metal at all touching an edge that has no DEF pin
5. every DEF pin has exactly one label of its name, on the label layer of the DEF layer, on the piece of metal that covers its rectangles;
   no label with a name that is not a DEF pin; no two pins on one piece of metal
Exit 0 only if everything passes. Run inside the course container (needs klayout.db)."""
import os
import re
import sys
import klayout.db as db

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
gds = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, 'gds', 'dbs_afe_top.gds')
deff = sys.argv[2] if len(sys.argv) > 2 else os.path.join(REPO, 'AFE', 'review', 'sim', 'organizer', 'E02_A.def')
METAL = {'Metal1': 34, 'Metal2': 36, 'Metal3': 42, 'Metal4': 46, 'Metal5': 81}      # GF180MCU drawing layers (datatype 0; labels = datatype 10)
nfail = 0


def R(ok, what):
    global nfail
    nfail += 0 if ok else 1
    print('%s  %s' % ('PASS' if ok else 'FAIL', what))


t = open(deff).read()
u = float(re.search(r'UNITS DISTANCE MICRONS (\d+)', t).group(1))
die = [int(v) / u for v in re.search(r'DIEAREA \( (\d+) (\d+) \) \( (\d+) (\d+) \)', t).groups()]
pins = {}
for nm, body in re.findall(r'- (\S+) \+ NET \S+ \+ DIRECTION \S+ \+ USE \S+(.*?)\+ FIXED \( 0 0 \) N ;', t, re.S):
    pins[nm] = [(m[0], [int(v) / u for v in m[1:]]) for m in re.findall(r'LAYER (\S+) \( (\d+) (\d+) \) \( (\d+) (\d+) \)', body)]
npin_decl = int(re.search(r'PINS (\d+) ;', t).group(1))
nrect = sum(len(v) for v in pins.values())
print('DEF %s: DIEAREA %g x %g um, %d pins, %d rectangles, layers %s' % (os.path.basename(deff), die[2], die[3], len(pins), nrect, sorted(set(l for v in pins.values() for l, _ in v))))
print('GDS %s' % os.path.relpath(gds, REPO))
R(len(pins) == npin_decl, 'DEF parsed completely: %d of the %d declared pins' % (len(pins), npin_decl))

ly = db.Layout()
ly.read(gds)
top = ly.top_cells()[0]
d = ly.dbu
I = lambda v: int(round(v / d))
bb = top.dbbox()
R(len(ly.top_cells()) == 1 and [bb.left, bb.bottom, bb.right, bb.top] == die, '1  one top cell %s, bounding box (%g, %g) .. (%g, %g) = DIEAREA' % (top.name, bb.left, bb.bottom, bb.right, bb.top))


def reg(layer, dt=0):
    i = ly.find_layer(layer, dt)
    return db.Region(top.begin_shapes_rec(i)).merged() if i is not None else db.Region()


m = {n: reg(l) for n, l in METAL.items()}
W_, H_ = die[2], die[3]
# 2. coverage
defreg = {}
miss = []
for nm, rl in pins.items():
    for layer, r in rl:
        b = db.Region(db.Box(I(r[0]), I(r[1]), I(r[2]), I(r[3])))
        defreg.setdefault(layer, db.Region()).insert(db.Box(I(r[0]), I(r[1]), I(r[2]), I(r[3])))
        if not (b - m[layer]).is_empty():
            miss.append('%s %s' % (nm, r))
R(not miss, '2  all %d DEF rectangles are covered by drawn metal of their layer%s' % (nrect, '' if not miss else ': NOT covered: ' + '; '.join(miss[:6])))
# 3. / 4. the edge strips
allr = [r for rl in pins.values() for _, r in rl]
sides = {'W': any(r[0] == 0 for r in allr), 'S': any(r[1] == 0 for r in allr), 'E': any(r[2] == W_ for r in allr), 'N': any(r[3] == H_ for r in allr)}
depth = {'W': max([r[2] for r in allr if r[0] == 0] or [1.0]), 'N': max([H_ - r[1] for r in allr if r[3] == H_] or [1.0]), 'S': 1.0, 'E': 1.0}
strip = {'W': db.Box(0, 0, I(depth['W']), I(H_)), 'N': db.Box(0, I(H_ - depth['N']), I(W_), I(H_)), 'S': db.Box(0, 0, I(W_), I(depth['S'])), 'E': db.Box(I(W_ - depth['E']), 0, I(W_), I(H_))}
line = {'W': db.Box(0, 0, 1, I(H_)), 'N': db.Box(0, I(H_) - 1, I(W_), I(H_)), 'S': db.Box(0, 0, I(W_), 1), 'E': db.Box(I(W_) - 1, 0, I(W_), I(H_))}
print('pin edges of the DEF: %s (strip depth %s um)' % ([s for s in 'WNES' if sides[s]], {s: depth[s] for s in 'WNES' if sides[s]}))
for layer, dr in defreg.items():
    pinstrip = db.Region()
    for s in 'WNES':
        if sides[s]:
            pinstrip.insert(strip[s])
    x = (m[layer] & pinstrip.merged()) ^ dr.merged()
    R(x.is_empty(), '3  %s inside the pin strips is exactly the DEF rectangles%s' % (layer, '' if x.is_empty() else ': %d differing pieces, %.3f um2, e.g. %s' % (x.count(), x.area() * d * d, x[0].bbox().to_dtype(d))))
    for n, r_ in m.items():
        if n == layer:
            continue
        o = r_ & pinstrip.merged()
        R(o.is_empty(), '4  no %s inside the pin strips%s' % (n, '' if o.is_empty() else ': %d pieces, e.g. %s' % (o.count(), o[0].bbox().to_dtype(d))))
for s in 'WNES':
    if not sides[s]:
        hit = [n for n, r_ in m.items() if not (r_ & db.Region(line[s])).is_empty()]
        R(not hit, '4  edge %s (no DEF pin): no metal touches it%s' % (s, '' if not hit else ': ' + ', '.join(hit)))
# 5. labels
labels = []
for li in ly.layer_indexes():
    inf = ly.get_info(li)
    for sh in top.shapes(li).each():
        if sh.is_text():
            labels.append((sh.text.string, inf.layer, inf.datatype, sh.text.x, sh.text.y))
names = [l[0] for l in labels]
R(sorted(names) == sorted(pins), '5  top-cell labels = the DEF pin names, each exactly once (%d labels)%s' % (
    len(labels), '' if sorted(names) == sorted(pins) else ': only in GDS %s, only in DEF %s' % (sorted(set(names) - set(pins)), sorted(set(pins) - set(names)))))
bad = []
polys = {layer: list(m[layer].each()) for layer in defreg}
owner = {}
for nm, rl in pins.items():
    lab = [l for l in labels if l[0] == nm]
    if len(lab) != 1:
        bad.append('%s: %d labels' % (nm, len(lab)))
        continue
    _, ll, ldt, lx, ly_ = lab[0]
    layer = rl[0][0]
    if ll != METAL[layer] or ldt != 10:
        bad.append('%s: label on %d/%d, not %d/10' % (nm, ll, ldt, METAL[layer]))
        continue
    home = [i for i, p in enumerate(polys[layer]) if p.inside(db.Point(lx, ly_))]
    if not home:
        bad.append('%s: label not on drawn %s' % (nm, layer))
        continue
    if owner.setdefault((layer, home[0]), nm) != nm:
        bad.append('%s shares a piece of metal with %s' % (nm, owner[(layer, home[0])]))
    hp = db.Region(polys[layer][home[0]])
    for _, r in rl:
        if not (db.Region(db.Box(I(r[0]), I(r[1]), I(r[2]), I(r[3]))) - hp).is_empty():
            bad.append('%s: rectangle %s is not on the labelled piece of metal' % (nm, r))
R(not bad, '5  every pin: one label on its layer, on the one piece of metal that covers all its DEF rectangles%s' % ('' if not bad else ': ' + '; '.join(bad[:8])))
print('RESULT check_def_pins: %s' % ('PASS' if not nfail else 'FAIL (%d)' % nfail))
sys.exit(1 if nfail else 0)
