"""R2A (rev2 baseline) helper: the extracted adc_ch wrapped by lptb.adc_env for the X2 closed-loop replay, at most 2 ngspice jobs machine-wide (rev2 override 4)."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); TB = os.path.dirname(H)
sys.path.insert(0, TB)
import lptb
PEX_ADC = os.path.join(lptb.LAY, 'sim', 'flow', 'adc_ch.pex.spice')
PEX_AMP = os.path.join(lptb.LAY, 'sim', 'flow', 'amp_ch.pex.spice')
OUT = os.environ.get('R2A_OUT') or os.path.join(lptb.LAY, 'sim', 'r2a')   # R2B: R2A_OUT / R2A_BIG redirect the outputs (re-runs on the R2B cell)                 # small logs / json committed; large .npz go to $AFE_SCRATCH/r2a
BIG = os.environ.get('R2A_BIG') or os.path.join(os.environ.get('AFE_SCRATCH', '/tmp/rev2_scratch'), 'r2a')
os.makedirs(OUT, exist_ok=True); os.makedirs(BIG, exist_ok=True)
def x2(adc=None):
    """returns (X, A) = (x2lib, x2_adc) wired to the extracted adc_ch (or to $R2A_ADC: 'schematic' = the design cells of AFE/adc), NPAR = 2"""
    adc = adc or os.environ.get('R2A_ADC', PEX_ADC)
    d = lptb.adc_env(adc)
    if os.environ.get('R2B_ADC_INC'):                  # R2B: ADC cell netlists replaced by candidate files (e.g. a dac_sw with other driver sizes), schematic mode only
        os.environ['X2_ADC_INC'] = os.environ['R2B_ADC_INC']
    sys.path.insert(0, os.path.join(lptb.ADC, 'scripts'))
    import x2lib as X, x2_adc as A
    X.NPAR = 2
    _cr = X.check_resources
    X.check_resources = lambda min_gb=1.5, min_mb=1200: _cr(1.5, min_mb)      # rev2 override 3: stop below 1.5 GB on /foss/designs (x2lib default 4 GB)
    return X, A, d


def seed_cal(X, ck, cal):
    """first-pass predictor (guesses only; every decision is the simulated comparator): theta0, per-bit threshold shifts and alpha of the L1b run of the same extracted cell
    (AFE/layout/sim/post/adc_codes.json, info.predictor / values.alpha)"""
    import json, re, numpy as np
    d = json.load(open(os.path.join(lptb.POST, 'adc_codes.json')))['corners'][ck]; lsb = X.COR[ck][2] / 4096
    fi = d['info']['predictor']; th = float(re.search(r'theta0 ([-+0-9.]+) LSB', fi).group(1))
    sh = [float(x) for x in re.search(r'b11\.\.b0 \[LSB\] (.*)$', fi).group(1).split()]
    cal.theta = th * lsb; cal.gw = np.array(sh[::-1]) * lsb; cal.alpha = float(d['values']['alpha'])
    return 'seeded from L1b (sim/post/adc_codes.json %s): theta0 %+.2f LSB, alpha %.4f, per-bit b11..b0 %s' % (ck, th, cal.alpha, ' '.join('%+.2f' % x for x in sh))
