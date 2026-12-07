#!/bin/bash
#SBATCH --job-name=primes-test
#SBATCH --account=compfor203f26s001_class
#SBATCH --partition=standard
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=1G
#SBATCH --time=00:10:00
#SBATCH --output=logs/%x-%j.out
#SBATCH --error=logs/%x-%j.err

cd "$SLURM_SUBMIT_DIR"
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK

module load mamba
eval "$(conda shell.bash hook)"
conda activate prime-counter

echo "Job ID: $SLURM_JOB_ID   Host: $(hostname)   Cores: $SLURM_CPUS_PER_TASK"
python prime_number_counter.py