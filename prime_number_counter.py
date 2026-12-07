import time
from multiprocessing import Pool
import os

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


# written by Claude and modified by Eleanor Conner

if __name__ == "__main__":
    N = 4_000_000          # count primes below this number
    CHUNK_SIZE = 100_000   # numbers per chunk
    N_CORES = int(os.environ.get("SLURM_CPUS_PER_TASK", "1"))    

    all_chunks = make_chunks(N, CHUNK_SIZE)

    # --- serial version: one core counts every chunk, one after another ---
    t0 = time.perf_counter()
    serial_total = 0
    for chunk in all_chunks:
        serial_total += count_chunks(chunk)
    serial_time = time.perf_counter() - t0

    # --- parallel version: N_CORES workers share the same chunks ---
    t0 = time.perf_counter()
    parallel_total = count_parallel(all_chunks, N_CORES)
    parallel_time = time.perf_counter() - t0

    print(f"Serial:   {serial_total:,} primes in {serial_time:.2f} s")
    print(f"Parallel: {parallel_total:,} primes in {parallel_time:.2f} s  ({N_CORES} cores)")
    print(f"Same answer? {serial_total == parallel_total}")
    print(f"Speedup: {serial_time / parallel_time:.2f}x")

# end of Claude section