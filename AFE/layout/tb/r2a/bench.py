import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2alib as R
X, A, d = R.x2()
ck = sys.argv[1]; vins = [float(v) for v in sys.argv[2].split(',')]
t0 = time.time(); cal, rows, exps = A.static(ck, vins, log=print, tag='r2bench')
for r in rows: print('ROW', r)
print('WALL', time.time() - t0, 'per conversion', (time.time() - t0) / len(vins))
