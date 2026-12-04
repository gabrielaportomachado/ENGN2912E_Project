#!/bin/bash
# R2A run queue (attempt 2, reduced plan for ff85 / ss-40 after the throughput measurement): waits for the typ jobs already running (PIDs 98420 / 98447), then
# lane A: typ report -> ff85 / ss-40 linearity (coarse 24-LSB pitch, all 63 windows) + reports;  lane B: typ 0.45 V N=256, typ chain N=128, ff85 / ss-40: 0.49 / 0.45 V N=128, chain N=64.
# every ngspice goes through x2lib's machine-wide slots (NPAR = 2); timeout per task; each ngspice job is also killed by x2lib after 90 min.
export AFE_SCRATCH=${AFE_SCRATCH:-/tmp/rev2_scratch} AFE_SLOTS=2
cd "$(dirname "$0")"; L=$AFE_SCRATCH/r2a
chk() { a=$(df -k /foss/designs | awk 'NR==2{print $4}'); [ "$a" -lt 1572864 ] && { echo "STOP: /foss/designs below 1.5 GB" | tee -a $L/queue.log; exit 3; }; }
run() { chk; echo "$(date '+%F %T') start $*" >> $L/queue.log; timeout "$1" python3 "${@:2}" > $L/$(echo "${@:2}" | tr ' /' '__').out 2>&1; echo "$(date '+%F %T') end rc=$? $*" >> $L/queue.log; }
if [ "$1" = A ]; then
  while kill -0 98420 2>/dev/null; do sleep 30; done; echo "$(date '+%F %T') end (pid 98420) r2a_lin.py typ all" >> $L/queue.log
  python3 r2a_lin_report.py typ >> $L/queue.log 2>&1
  for ck in ff85 ss-40; do run 14400 r2a_lin.py $ck all 24; python3 r2a_lin_report.py $ck >> $L/queue.log 2>&1; done
else
  while kill -0 98447 2>/dev/null; do sleep 30; done; echo "$(date '+%F %T') end (pid 98447) r2a_enob.py typ 0.49 256" >> $L/queue.log
  run 7200 r2a_enob.py typ 0.45 256
  run 14400 r2a_chain.py typ 128 3
  for ck in ff85 ss-40; do
    run 7200 r2a_enob.py $ck 0.49 128 13
    run 7200 r2a_enob.py $ck 0.45 128 13
    run 14400 r2a_chain.py $ck 64 1
  done
fi
