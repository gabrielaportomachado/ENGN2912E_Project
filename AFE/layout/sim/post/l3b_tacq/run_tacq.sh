#!/bin/bash
# T_ACQ diagnostic stream for one corner: $1 = corner
cd /foss/designs/ENGN2912E_Project
export AFE_SCRATCH=/tmp/l3b_scratch AFE_SLOTS=2
c=$1
for x in 2:493.35e-6 4:980.05e-6; do
  k=${x%%:*}; tfr=${x##*:}; o=/tmp/l3b_scratch/tacq/out_x${k}; mkdir -p $o
  echo "### $(date +%T) START tacq x$k $c (TFR $tfr)"; df -h /foss/designs | tail -1
  X2_TFR=$tfr X2_TFR_TAG=x$k timeout -k 60 5400 python3 /tmp/l3b_scratch/tacq/tb_e2e_tacq.py --netlist AFE/layout/sim/flow/amp_ch.pex.spice --adc AFE/layout/sim/flow/adc_ch.pex.spice --corner $c --out $o
  echo "### $(date +%T) END rc=$? tacq x$k $c"
done
