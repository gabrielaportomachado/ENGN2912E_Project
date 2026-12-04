#!/bin/bash
# R2A run queue (attempt 2): two lanes; every ngspice goes through x2lib's machine-wide slots (NPAR = 2 set by r2alib), so the lanes share 2 jobs.
# timeout per task; each ngspice job is also killed by x2lib after 90 min (wall=5400).
# usage: bash run_r2a.sh A|B
export AFE_SCRATCH=${AFE_SCRATCH:-/tmp/rev2_scratch} AFE_SLOTS=2
cd "$(dirname "$0")"; L=$AFE_SCRATCH/r2a
chk() { a=$(df -k /foss/designs | awk 'NR==2{print $4}'); [ "$a" -lt 1572864 ] && { echo "STOP: /foss/designs below 1.5 GB" | tee -a $L/queue.log; exit 3; }; }
run() { chk; echo "$(date '+%F %T') start $*" >> $L/queue.log; timeout "$1" python3 "${@:2}" > $L/$(echo "${@:2}" | tr ' /' '__').out 2>&1; echo "$(date '+%F %T') end rc=$? $*" >> $L/queue.log; }
if [ "$1" = A ]; then
  for ck in typ ff85 ss-40; do run 14400 r2a_lin.py $ck all; python3 r2a_lin_report.py $ck >> $L/queue.log 2>&1; done
else
  for ck in typ ff85 ss-40; do
    run 7200 r2a_enob.py $ck 0.49 256
    run 7200 r2a_enob.py $ck 0.45 256
    run 14400 r2a_chain.py $ck 128 3
  done
fi
