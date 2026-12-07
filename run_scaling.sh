#!/bin/bash
#SBATCH --job-name=primes
#SBATCH --account=compfor203f26s001_class
#SBATCH --partition=standard
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=00:30:00
#SBATCH --output=logs/%x-%j.out
#SBATCH --error=logs/%x-%j.err

# One run of the prime counter. The core count is set by submit_all.sh
# (sbatch --cpus-per-task=...), which overrides the default of 1 above.
# Usage: sbatch --cpus-per-task=<cores> run_scaling.sh <N>

cd "$SLURM_SUBMIT_DIR"
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK

module load mamba
eval "$(conda shell.bash hook)"
conda activate prime-counter

echo "Job ID: $SLURM_JOB_ID   Host: $(hostname)   Cores: $SLURM_CPUS_PER_TASK   N: $1"
python prime_number_counter.py "$1"