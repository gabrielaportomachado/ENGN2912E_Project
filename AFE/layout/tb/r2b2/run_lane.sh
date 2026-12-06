#!/bin/bash
# R2B2 run queue lane: each argument is one job "ENV=... ENV2=... -- args of r2b2_amp_settle.py"; runs them in order, one at a time, each under timeout 5400 s (90 min).
cd /foss/designs/ENGN2912E_Project
export AFE_SCRATCH=${AFE_SCRATCH:-/tmp/rev2_scratch} AFE_SLOTS=2
S=${R2B2_SCRIPT:-AFE/layout/tb/r2b2/r2b2_amp_settle.py}
for job in "$@"; do
  envs=${job%%--*}; args=${job#*--}
  echo "== $(date +%H:%M:%S) START $job"
  env $envs timeout 5400 python3 $S $args > /dev/null 2>&1; rc=$?
  echo "== $(date +%H:%M:%S) END rc=$rc $job"
done
