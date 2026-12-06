#!/bin/bash
cd /foss/designs/ENGN2912E_Project/AFE/layout/tb/r2b3; export AFE_SCRATCH=/tmp/rev2_scratch AFE_SLOTS=2
S=/foss/designs/ENGN2912E_Project/AFE/adc/spice; U=/tmp/rev2_scratch/r2b/cand/dac_units_r2a.spice; D=/tmp/rev2_scratch/r2b3/var
for ck in typ ff85 ss-40; do
 R2B3_INC="$U:$S/dac_sw.spice:$S/comparator_params.spice:$D/comparator_pre1.spice:$S/vhalf.spice" R2B_TAG=_pre1 python3 r2b3_win.py SCH $ck 1024,512,1536 > $D/pre1_$ck.out 2>&1
done
