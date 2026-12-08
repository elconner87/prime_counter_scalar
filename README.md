# Parallel prime counting on Great Lakes

How many primes are there below 50 million, how close does the Prime Number
Theorem's estimate (N / ln N) get, and how much faster does it run with more cores?

The program splits 0 to N into chunks of 100,000 numbers and counts the primes in
each one by division. The serial version (count_serial) does every chunk on one core,
and the parallel version (count_parallel) hands the same chunks to a
multiprocessing.Pool of workers, so both give the same answer. My write-up is in REPORT.md.

## Files

- `prime_number_counter.py`: the program
- `environment.yml`: the conda environment (Python 3.12, matplotlib, pytest)
- `run_test.sh`: short test job to make sure everything works
- `run_scaling.sh` and `submit_all.sh`: run the full study and save the job IDs
- `get_accounting.sh`: saves the sacct and seff reports
- `analyze.py`: makes the speedup table and plot
- `tests/test_primes.py`: tests
- `job_log.md`, `results/`, `logs/`: job IDs, results, and SLURM logs from my runs

## How to reproduce on Great Lakes

1. Get the code and set up the environment (only once). If you're on a different
   SLURM account, change the `--account` line in `run_test.sh` and `run_scaling.sh`.
```bash
git clone https://github.com/elconner87/prime_counter_scalar.git
cd prime_counter_scalar
module load mamba
conda env create -f environment.yml
mkdir -p logs
```

2. Run the tests and a quick test job. The log in `logs/` should say 283,146 primes
   for both versions.
```bash
eval "$(conda shell.bash hook)"
conda activate prime-counter
python -m pytest
sbatch run_test.sh
```

3. Run the full study: 18 jobs at N = 50,000,000 (1, 2, 4, 8, 16 and 32 cores,
   3 times each) plus 2 one-core jobs at smaller N. It took about an hour for me
   because the class account only runs 2 jobs at a time.
```bash
bash submit_all.sh
```

4. Once `squeue -u $USER` is empty, get the SLURM reports and make the table and plot
   (`results/speedup.png`):
```bash
bash get_accounting.sh
python analyze.py
```

To try it on a laptop: `python prime_number_counter.py 1000000` (1 core), or
`SLURM_CPUS_PER_TASK=4 python prime_number_counter.py 1000000` (4 workers).

## AI assistance

I used Claude (Anthropic) mostly to help draft code, following the course's AI
guidelines. The parts drafted with Claude are marked in comments. I reviewed all
of the code and understand it.
