#!/bin/bash
# R2B2 step 2: the amp golden testbenches (the run_baselines.sh amp set) on a SCHEMATIC candidate (AFE_AMP_SUBST = the candidate copies of the design files), results in $1 (not baseline/).
# usage: run_tb_cand.sh OUTDIR "base=file,base=file"     (one job at a time through the flow.py slots; THD settled: --pre 20)
cd /foss/designs/ENGN2912E_Project
export AFE_SCRATCH=${AFE_SCRATCH:-/tmp/rev2_scratch} AFE_SLOTS=2 AFE_AMP_SUBST="$2"; O=$1; mkdir -p $O
run(){ echo "### $(date +%H:%M:%S) $*"; timeout 5400 python3 "$@" --out $O 2>&1 | grep -E "^RESULT|^ERROR|^WARNING|Traceback|Error" ; }
for c in amp_ac amp_noise amp_psrr amp_loop amp_pwrup amp_reset; do run AFE/layout/tb/tb_$c.py --corner all; done
run AFE/layout/tb/tb_amp_thd.py --corner all --pre 20
for c in amp_ac amp_noise amp_psrr amp_pwrup amp_reset; do run AFE/layout/tb/tb_$c.py --corner all --junction; done
run AFE/layout/tb/tb_amp_thd.py --corner all --pre 20 --junction
run AFE/layout/tb/tb_amp_reset.py --corner all --os 10m,100m --host-rst 0.1
run AFE/layout/tb/tb_amp_reset.py --corner all --os 10m,100m --host-rst 0.1 --junction
echo "### $(date +%H:%M:%S) done"
