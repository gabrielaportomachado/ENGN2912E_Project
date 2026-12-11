#!/bin/bash
# R2E step 4: tb_top_supply.py with the PDK dvdd / dvss cells (--pads-supply) instead of Rp + Lp + 1 pF; SCLK 2 MHz (the pinned operating point) first, then 3 MHz as a what-if.
# Same netlist (adc_ch.pex.spice), same models (AFE/layout/sim/r2c/supply_model_r2c_<corner>.json) as the pinned runs AFE/layout/sim/r2c/supply_<corner>_sclk2 and AFE/layout/sim/r2d/rep3.
export PATH="/foss/tools/klayout:/foss/tools/bin:/foss/tools/ngspice/bin:$PATH"
export AFE_SCRATCH=${AFE_SCRATCH:-/tmp/rev2_scratch} AFE_SLOTS=${AFE_SLOTS:-2} X2_NPAR=${X2_NPAR:-2}
cd "$(dirname "$0")/../../../.." || exit 1
for S in 2 3; do
  mkdir -p $AFE_SCRATCH/r2e/supply_pads_${S}mhz
  for C in typ ff-40; do
    timeout 7200 python3 AFE/layout/tb/tb_top_supply.py --netlist AFE/layout/sim/flow/adc_ch.pex.spice --corner $C --model AFE/layout/sim/r2c/supply_model_r2c_$C.json --sclk $S --pads-supply --out $AFE_SCRATCH/r2e/supply_pads_${S}mhz >> $AFE_SCRATCH/r2e/supply_pads_${S}mhz/run.log 2>&1
  done
done
echo CHAIN_DONE > $AFE_SCRATCH/r2e/supply_pads_done.txt
