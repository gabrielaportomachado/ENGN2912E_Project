#!/usr/bin/env python3
"""check_identity_r23.py (REVIEW R23): without --pads / X2_PADS / X2_PADS_SUPPLY the benches written by the extended AFE/adc/scripts/x2lib.py, AFE/layout/tb/lptb.py and tb_top_stim.py are byte-identical
to those of the committed version before R23 (bd356bb).  x2lib: header / amp_channel (with and without TGATE) / ref_electrode / supply for every corner; lptb: pad_stim_patch and pad_models add nothing.
usage: python3 AFE/layout/sim/recpad/check_identity_r23.py      (old files written to a temp dir next to the new ones, deleted again; exit 1 on a difference)"""
import sys, os, importlib.util, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
for k in ('X2_PADS', 'X2_PADS_SUPPLY'):
    os.environ.pop(k, None)
OLDREV = 'bd356bb'
SC = os.path.join(REPO, 'AFE', 'adc', 'scripts'); TB = os.path.join(REPO, 'AFE', 'layout', 'tb')
sys.path.insert(0, SC); sys.path.insert(0, TB)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


old_path = os.path.join(SC, '_x2lib_old_r23.py')
open(old_path, 'w').write(subprocess.run(['git', 'show', '%s:AFE/adc/scripts/x2lib.py' % OLDREV], capture_output=True, text=True, check=True, cwd=REPO).stdout)
try:
    new = load(os.path.join(SC, 'x2lib.py'), 'x2lib_new'); old = load(old_path, 'x2lib_old')
finally:
    os.remove(old_path)
bad = n = 0
def cmp(name, a, b):
    global bad, n
    n += 1; same = a == b; bad += (not same)
    print('%-44s %s' % (name, 'IDENTICAL' if same else 'DIFFERENT'))
model = dict(Rp=0.25, Lp=2e-9, Cm=74 * 1.593e-12, Cd=30 * 1.593e-12, Rs=10.0, Rd=3.0, Cpad=1e-12)
for ck in new.COR:
    cmp('x2lib.header %s (amp)' % ck, new.header(ck, 't', amp=True), old.header(ck, 't', amp=True))
    cmp('x2lib.header %s (no amp)' % ck, new.header(ck, 't', amp=False), old.header(ck, 't', amp=False))
cmp('x2lib.amp_channel tgate', new.amp_channel(0, ['Vs es0 0 0'], tgate=True), old.amp_channel(0, ['Vs es0 0 0'], tgate=True))
cmp('x2lib.amp_channel plain', new.amp_channel(0, ['Vs es0 0 0']), old.amp_channel(0, ['Vs es0 0 0']))
cmp('x2lib.ref_electrode', new.ref_electrode(), old.ref_electrode())
cmp('x2lib.supply ideal', new.supply(3.3), old.supply(3.3))
cmp('x2lib.supply model', new.supply(3.3, model, 'Idig vm 0 1m'), old.supply(3.3, model, 'Idig vm 0 1m'))
import lptb
L = ['Xsrc vd tis epad ref vosr vosf src_randles', 'Rstim stim ipg 1k']
cmp('lptb.pad_stim_patch (no --pads)', lptb.pad_stim_patch(L), L)
cmp('lptb.pad_models (no --pads)', lptb.pad_models('typ'), [])
print('R23 identity: %d checks, %d different -> %s' % (n, bad, 'PASS' if not bad else 'FAIL'))
sys.exit(1 if bad else 0)
