#!/bin/bash
# R2E step 3: the analog signal pads (E, IPG, REF: gf180mcu_fd_io__asig_5p0 + 2 nH / 0.25 ohm bond wire + 2 pF) in tb_top_e2e.py and tb_top_stim.py, 3 corners, extracted cells.
# Results go to $AFE_SCRATCH/r2e/{e2e,stim}_pads (small json / logs are copied to AFE/layout/sim/r2e/ by the caller).  X2_NPAR=1: one x2 ngspice job at a time (common rule 4).
export PATH="/foss/tools/klayout:/foss/tools/bin:/foss/tools/ngspice/bin:$PATH"
export AFE_SCRATCH=${AFE_SCRATCH:-/tmp/rev2_scratch} AFE_SLOTS=${AFE_SLOTS:-1} X2_NPAR=${X2_NPAR:-1}
cd "$(dirname "$0")/../../../.." || exit 1
PADS=AFE/layout/sim/recpad/models/pads_io.spice
mkdir -p $AFE_SCRATCH/r2e/e2e_pads $AFE_SCRATCH/r2e/stim_pads
timeout 10800 python3 AFE/layout/tb/tb_top_stim.py --netlist AFE/layout/sim/flow/amp_ch.pex.spice --corner all --pads $PADS --out $AFE_SCRATCH/r2e/stim_pads > $AFE_SCRATCH/r2e/stim_pads/run.log 2>&1
timeout 14400 python3 AFE/layout/tb/tb_top_e2e.py --netlist AFE/layout/sim/flow/amp_ch.pex.spice --adc AFE/layout/sim/flow/adc_ch.pex.spice --corner all --pads $PADS --out $AFE_SCRATCH/r2e/e2e_pads > $AFE_SCRATCH/r2e/e2e_pads/run.log 2>&1
echo CHAIN_DONE > $AFE_SCRATCH/r2e/signal_pads_done.txt
