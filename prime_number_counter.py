import csv
import math
import os
import sys
import time
from multiprocessing import Pool

def is_prime(n: int) -> bool:
    # remove easy cases first
    if n < 2:
        return False
    if n < 4:
        return True
    if n % 2 == 0:
        return False

    # first divisor to try (other than 2)
    d = 3
    # d can never be greater than the sqrt of n because they come in pairs
    while d * d <= n:
        if n % d == 0:
            return False
        # only want odd numbers
        d += 2
    # if no divisor is found by then, it's prime
    return True


def count_primes(start: int, stop: int) -> int:
    count = 0
    for n in range(start, stop):
        if is_prime(n) is True:
            count += 1
    return count


def make_chunks(n: int, chunks_size: int) -> list[tuple[int, int]]:
    chunks = []
    for start in range(0, n, chunks_size):
        # stops after each added chunk but if it's not divisible by the 
        # chunk size it will stop at n rather than going over with the chunk size 
        stop = min(start + chunks_size, n)
        chunks.append((start, stop))
    return chunks


def count_chunks(chunk: tuple[int, int]) -> int:
    start, stop = chunk
    count = count_primes(start, stop)
    return count

def count_parallel(all_chunks: list[tuple[int, int]], n_cores: int) -> int:
    # written by Claude and modified for this project by Eleanor Conner
    with Pool(processes=n_cores) as pool:                 
        counts = pool.imap_unordered(count_chunks, all_chunks)   # hand out chunks, one at a time
        total = sum(counts)                                 # add up the answers
    return total

def count_serial(all_chunks: list[tuple[int, int]]) -> int:
    # Count primes in all chunks on one core one chunk after another.
    total = 0
    for chunk in all_chunks:
        total += count_chunks(chunk)
    return total


# written by Claude and modified by Eleanor Conner

def save_result(row: dict, path: str) -> None:
    # Write one run's results to its own CSV file
    os.makedirs("results", exist_ok=True)       # create results/ if it doesn't exist
    with open(path, "w", newline="") as f:      # "w" = write a new file
        writer = csv.DictWriter(f, fieldnames=list(row.keys()))
        writer.writeheader()                    # first line: column names
        writer.writerow(row)                    # second line: this run's numbers


if __name__ == "__main__":
    t_start = time.perf_counter()

    # --- settings ---
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 4_000_000
    CHUNK_SIZE = 100_000
    N_CORES = int(os.environ.get("SLURM_CPUS_PER_TASK", "1"))
    JOB_ID = os.environ.get("SLURM_JOB_ID", "local")

    # --- serial section 1: set up the work ---
    all_chunks = make_chunks(N, CHUNK_SIZE)
    t_setup_done = time.perf_counter()

    # --- parallelizable section: count the primes ---
    if N_CORES == 1:
        total = count_serial(all_chunks)            # true serial baseline, no Pool
    else:
        total = count_parallel(all_chunks, N_CORES)
    t_count_done = time.perf_counter()

    # --- serial section 2: compare with the Prime Number Theorem ---
    estimate = N / math.log(N)
    percent_off = 100 * (total - estimate) / total
    t_end = time.perf_counter()

    row = {
        "job_id": JOB_ID,
        "n_cores": N_CORES,
        "N": N,
        "chunk_size": CHUNK_SIZE,
        "prime_count": total,
        "pnt_estimate": round(estimate),
        "time_setup_s": round(t_setup_done - t_start, 6),
        "time_count_s": round(t_count_done - t_setup_done, 6),
        "time_finish_s": round(t_end - t_count_done, 6),
        "time_total_s": round(t_end - t_start, 6),
    }
    save_result(row, f"results/timing_{JOB_ID}.csv")

    print(f"Job {JOB_ID}: N = {N:,}, cores = {N_CORES}")
    print(f"Primes below N:        {total:,}")
    print(f"N / ln N estimate:     {estimate:,.0f}  ({percent_off:.1f}% below the true count)")
    print(f"Setup time:            {row['time_setup_s']:.6f} s")
    print(f"Counting time:         {row['time_count_s']:.3f} s")
    print(f"Finish time:           {row['time_finish_s']:.6f} s")
    print(f"Total time:            {row['time_total_s']:.3f} s")

# end of Claude section