#!/bin/bash
# Save SLURM's records of all my jobs since Dec 7 (to cross-check timings).
# Run on Great Lakes after all jobs finish:  bash get_accounting.sh

sacct -u $USER -S 2026-12-07 \
    --format=JobID,JobName%15,AllocCPUS,State,Elapsed,TotalCPU,MaxRSS,NodeList \
    > results/sacct_report.txt

for id in $(sacct -u $USER -S 2026-12-07 -X -n -o JobID); do
    seff $id
done > results/seff_report.txt
