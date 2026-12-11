#!/usr/bin/env python3
"""decode_flat.py (R2E step 6): reads tb_out.txt of mk_flat_deck.py --spi-short (wrdata, wr_singlescale: time then one column per vector in the .save order cs sclk din rstn dout vdd [...]),
finds the SCLK rising edges (1.65 V crossings) and prints DOUT at each edge (the host samples there; SPI mode 0) plus the supply, CS, the DOUT level while CS is high, and the first DOUT edge.
usage: decode_flat.py tb_out.txt [--vdd 3.3]   -> text; the expected word is the STATUS 0xA000 = 1 0 1 0 0 0 0 0 ... (SPI_FRAME.md 2.2)"""
import sys, numpy as np
f = sys.argv[1]; V = 3.3
a = np.loadtxt(f, skiprows=1); t = a[:, 0]; cs, sclk, din, rstn, dout, vdd = (a[:, i] for i in range(1, 7))
h = V / 2
print('rows %d, t = %.3f .. %.3f us, VDD(end) %.3f V' % (len(t), t[0] * 1e6, t[-1] * 1e6, vdd[-1]))
i0 = np.where((cs[:-1] > h) & (cs[1:] <= h))[0]
print('CS falls at %s us' % (', '.join('%.3f' % (t[i] * 1e6) for i in i0)))
m = t < (t[i0[0]] if len(i0) else 0)
if m.any():
    print('DOUT before CS falls: min %.3f max %.3f V (tri-state / preset)' % (dout[m & (t > t[0] + 2.2e-6)].min() if (m & (t > t[0] + 2.2e-6)).any() else dout[m].min(), dout.max() if False else dout[m].max()))
ed = np.where((sclk[:-1] < h) & (sclk[1:] >= h))[0]
bits = []
for k, i in enumerate(ed):
    ts = t[i]; v = float(np.interp(ts - 5e-9, t, dout)); bits.append(1 if v > h else 0)
    print('SCLK rising edge %2d at %.3f us: DOUT %.3f V -> %d' % (k + 1, ts * 1e6, v, bits[-1]))
print('bits read: %s   (expected status word 1010 0000 ...)' % ''.join(map(str, bits)))
