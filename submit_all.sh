#!/bin/bash
# Submits every job for the project and records each job ID.
# Run on a Great Lakes login node with:  bash submit_all.sh

mkdir -p logs results
[ -f results/submitted_jobs.csv ] || echo "job_id,cores,N,study,repeat" > results/submitted_jobs.csv

# Scaling study: same N, 6 core counts, 3 repeats each (18 jobs)
N=50000000
for cores in 1 2 4 8 16 32; do
    for rep in 1 2 3; do
        jobid=$(sbatch --parsable --cpus-per-task=$cores --job-name=primes-p$cores run_scaling.sh $N)
        echo "$jobid,$cores,$N,scaling,$rep" >> results/submitted_jobs.csv
        echo "Submitted job $jobid: $cores cores, N = $N, repeat $rep"
    done
done

# Problem-size study: 1 core, smaller N (2 jobs; N = 50,000,000 is covered above)
for n in 12500000 25000000; do
    jobid=$(sbatch --parsable --cpus-per-task=1 --job-name=primes-size run_scaling.sh $n)
    echo "$jobid,1,$n,problem_size,1" >> results/submitted_jobs.csv
    echo "Submitted job $jobid: 1 core, N = $n"
done