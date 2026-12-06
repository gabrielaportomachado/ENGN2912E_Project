#!/bin/bash
# env R2B2_MAIN_ONLY=1: only the L2b set on the current PEX (the two reference runs at the end are skipped)
# R2B2 step 5: the L2b amp testbenches on the extracted amp_ch (AFE/layout/sim/flow/amp_ch.pex.spice) at typ / ff85 / ss-40, results in AFE/layout/sim/post (read by gate.py L2b);
# THD settled (--pre 20: the sine runs 20 s before the record).  Then the settled THD of the AS-BUILT 15 pF cell at ff85 ($AFE_SCRATCH/pex15/amp_ch.pex.spice = git HEAD before R2B2) -> sim/r2b2/thd15.
cd /foss/designs/ENGN2912E_Project
export AFE_SCRATCH=${AFE_SCRATCH:-/tmp/rev2_scratch} AFE_SLOTS=2; unset AFE_AMP_SUBST
N=AFE/layout/sim/flow/amp_ch.pex.spice; O=AFE/layout/sim/post
run(){ echo "### $(date +%H:%M:%S) $*"; timeout 5400 python3 "$@" 2>&1 | grep -E "^RESULT|^ERROR|^WARNING|Traceback|Error" ; }
for c in amp_ac amp_noise amp_psrr amp_loop amp_pwrup amp_reset; do run AFE/layout/tb/tb_$c.py --netlist $N --corner all --out $O; done
run AFE/layout/tb/tb_amp_thd.py --netlist $N --corner all --pre 20 --out $O
for c in amp_ac amp_noise amp_psrr amp_pwrup amp_reset; do run AFE/layout/tb/tb_$c.py --netlist $N --corner all --junction --out $O; done
run AFE/layout/tb/tb_amp_thd.py --netlist $N --corner all --pre 20 --junction --out $O
run AFE/layout/tb/tb_amp_reset.py --netlist $N --corner all --os 10m,100m --host-rst 0.1 --out $O
run AFE/layout/tb/tb_amp_reset.py --netlist $N --corner all --os 10m,100m --host-rst 0.1 --junction --out $O
[ -n "$R2B2_MAIN_ONLY" ] || run AFE/layout/tb/tb_amp_thd.py --netlist $AFE_SCRATCH/pex15/amp_ch.pex.spice --corner ff85 --pre 20 --out AFE/layout/sim/r2b2/thd15
[ -n "$R2B2_MAIN_ONLY" ] || run AFE/layout/tb/tb_amp_thd.py --corner all --pre 20 --out AFE/layout/sim/r2b2/thd20_sch      # schematic 20 pF, settled: the reference for the settled PEX THD (the baseline THD starts at the DC point)
echo "### $(date +%H:%M:%S) done"
