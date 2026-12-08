# Project 2 report: parallel prime counting on Great Lakes

Eleanor Conner, CompFor 203

## 1. Overview: what I calculated

**Question.** How many prime numbers are there below N = 50,000,000, and how
well does the Prime Number Theorem's estimate, N / ln N, predict that count?

**Method.** A number n is prime if no d with 2 ≤ d ≤ √n divides it, so the
program tests each number by division: it checks 2, then only odd
divisors up to √n. The range 0 to N is split into 500 chunks of 100,000 numbers
each so that when a core is done with its chunk it can move on to the next one
instead of being done and not doing anything while a worker with bigger numbers
is still working.

- **Serial baseline** count_serial: one core counts the chunks one after
  another.
- **Parallel version** count_parallel: a multiprocessing.Pool of p worker
  processes; each worker takes one chunk at a time and grabs the next chunk
  when it finishes. The chunk counts are added up at the end.

Both versions run the same function, count_chunks, on the same chunks, so
they'll get the same answer. Every run found 3,001,134 primes, matching
the known value of 3,001,134.

**More on why many small chunks instead of just enough**
Checking a large prime takes more work than checking a small one (about √n / 2 trial divisions),
so numbers near 50 million cost far more than numbers near 1 million.
Splitting 0 to N into equal blocks would give the last worker much more work than
the first which would make the speedup a lot less. Many small chunks
handed out on demand keep all workers busy until the end.

**Prime Number Theorem result.** N / ln N = 2,820,471, which is 6.0% below the
true count. The estimate does get better as N gets bigger but pretty slowly:

| N | Primes below N | N / ln N | How far below |
|---|---|---|---|
| 4,000,000 | 283,146 | 263,127 | 7.1% |
| 12,500,000 | 818,703 | 764,936 | 6.6% |
| 25,000,000 | 1,565,927 | 1,467,620 | 6.3% |
| 50,000,000 | 3,001,134 | 2,820,471 | 6.0% |

So it's close but it always guesses a little low. The theorem only says the
ratio goes to 1 when N goes to infinity, and at 50 million it's still about 6% off.

**Runs.** All jobs used the Great Lakes standard partition, N = 50,000,000,
and 1, 2, 4, 8, 16 and 32 cores, with 3 repeats each (job IDs are in
results/submitted_jobs.csv and job_log.md).

## 2. Results

The times are from time.perf_counter() inside the code. Each one is the mean of
3 runs with N = 50,000,000.

| Cores p | Mean time (s) | Std dev (s) | Speedup T(1)/T(p) | Efficiency S(p)/p | Amdahl prediction |
|---|---|---|---|---|---|
| 1 | 626.4 | 15.07 | 1.00 | 1.000 | 1.00 |
| 2 | 308.1 | 0.36 | 2.03 | 1.017 | 2.00 |
| 4 | 154.0 | 0.39 | 4.07 | 1.017 | 4.00 |
| 8 | 77.7 | 0.33 | 8.06 | 1.007 | 8.00 |
| 16 | 40.1 | 1.03 | 15.63 | 0.977 | 16.00 |
| 32 | 21.1 | 0.48 | 29.68 | 0.928 | 32.00 |

![Speedup plot](results/speedup.png)

Going from 1 core to 32 cores took the time from 626 seconds down to 21 seconds, so overall
it was 29.7 times faster (93% efficiency). The speedup is basically perfect up to
8 cores and then drops a little below the ideal line at 16 and 32.

The efficiency is a little over 1 for 2, 4 and 8 cores, which doesn't really
make sense since you can't do better than perfect speedup. I think it's because the
1-core runs were kind of unpredictable (610.0, 629.6 and 639.6 seconds, std dev of 15 seconds).
Each job ran on a different node and the nodes are shared with other people's
jobs, so the slow 1-core runs made T(1) bigger, which makes every speedup look
bigger. If I use the fastest 1-core run (610.0 seconds) as T(1) instead, the speedups
are 1.98, 3.96, 7.85, 15.21 and 28.91, which are all just under ideal.

I also checked the times against sacct (results/sacct_report.txt). The Elapsed
times line up with what the code measured, like 642, 612 and 631 seconds for the
1-core jobs and 22-23 seconds for the 32-core jobs. Elapsed is about 2 seconds longer on
average because it also counts loading the conda environment and starting
Python, which happen before my timers start. I use that in the Amdahl part though.

## 3. Is the program CPU-bound or memory-bound?

My program is CPU-bound, because it's limited by how fast the cores can do math
and not by how fast data gets moved from memory. I figured this because:

**1. It does a ton of math on almost no data.** To check one number n, the
program does up to about √n / 2 divisions. For a prime near 50 million that's
about 3,500 divisions. But the only things it's working with are single numbers
(n, d and the count), which stay right in the CPU. There aren't any big arrays 
its pulling from. Each worker just gets a (start, stop) pair and sends back one number 
the count. So it does a lot of computation for every byte it moves. A memory-bound 
program would be the other way around, doing a little bit of math on a lot of data that
has to keep coming in from memory.

**2. The speedup is almost linear.** If it were memory-bound, the speedup would
flatten out early, because all the cores on a node share the same memory
bandwidth so added more cores wouldnt matter after a certain point. Mine stays
close to the ideal line the whole way to 32 cores (8.06x on 8, 15.6x on 16,
29.7x on 32).

**3. The time grows with the amount of math, not the amount of data.** The
number of divisions grows roughly like N^1.5 / ln N, so doubling N should make
it take about 2^1.5 × (ln N / ln 2N) ≈ 2.71 times longer. That's pretty much
what happened with the 1-core runs:

| N | 1-core time (s) | Ratio to previous | Predicted ratio |
|---|---|---|---|
| 12,500,000 | 83.3 | | |
| 25,000,000 | 223.9 | 2.69 | 2.71 |
| 50,000,000 | 626.4 (mean) | 2.80 | 2.72 |

If moving data was the problem, doubling N should only about double the time,
since the amount of data only grows with N.

**4. seff shows high CPU use and barely any memory.** In
`results/seff_report.txt`, the 1-core job 469358 had a CPU efficiency of 99.38%,
so the core was busy computing almost the whole time instead of waiting around.
It only used 31 MB of memory (Memory Utilized), which is 1.51% of the 2 GB
I asked for. Something that uses this little memory can't really be held back
by memory.

## 4. Amdahl's Law analysis

Amdahl's Law says that if a fraction f of the run time can be parallelized, the
best speedup you can get on p cores is

S(p) = 1 / ((1 − f) + f / p), and as p goes to infinity the max is 1 / (1 − f).

**Getting f from my serial runs.** My code times three sections separately with
time.perf_counter():

- setup (serial): making the 500 chunks, about 0.00003 s
- counting (the parallel part): about 626 s
- finish (serial): comparing to N / ln N, about 0.00001 s

So f = counting time / total time, averaged over the three 1-core runs, which
comes out to 0.9999998. That makes the max speedup about 4 million and predicts
basically perfect speedup (S(p) ≈ p) for every core count I ran. That's the
Amdahl column in my table and the Amdahl line on the plot. That didn't seem
realistic to me though, since my measured speedup was lower than that at 16
and 32 cores.

**A better estimate using sacct.** My timers miss some serial stuff that
happens outside them, like loading the conda environment, starting Python and
importing things. Elapsed from sacct does include all of that. For the 1-core
jobs the mean Elapsed was 628.3 s, compared to 626.4 s inside Python, so about
1.9 s of every job is serial work my timers don't catch. That makes the serial
fraction 1.9 / 628.3 ≈ 0.003, so f ≈ 0.997, and the max speedup is about
1 / 0.003 ≈ 325.

| Cores p | Measured speedup (sacct times) | Amdahl prediction (f = 0.997) |
|---|---|---|
| 2 | 2.02 | 1.99 |
| 4 | 4.02 | 3.96 |
| 8 | 7.85 | 7.83 |
| 16 | 14.96 | 15.29 |
| 32 | 27.72 | 29.21 |

**Comparing what I measured to what Amdahl predicted.** Overall I got 29.7x
faster on 32 cores with my timers (27.7x using the sacct times). With f = 0.997
Amdahl predicts 29.2x, so that's pretty close, and up to 8 cores it matches
almost exactly. At 16 and 32 cores mine is a little lower than predicted. I
think these are the reasons:

1. **Imbalance at the end.** I think this is the biggest one. There are 500
   chunks and the ones near 50 million take the longest (about 1.9 s each, vs
   1.25 s on average). With 32 workers each one only does about 16 chunks, so at
   the very end some workers are done and just sitting there while others are
   still on their last big chunk. If the speedup was perfect the 32-core run
   would take 626.4 / 32 = 19.6 s, but it actually took 21.1 s. That 1.5 s gap
   is about one chunk's worth of time, which is what you'd expect from workers
   waiting at the end. At 16 cores the gap is about 1.0 s, and at 2-8 cores each
   worker has 60+ chunks so it barely matters.
2. **Overhead from starting the workers.** Making the Pool means starting 32
   separate Python processes, and every chunk and result has to get passed back
   and forth between the main process and the workers. That only takes a
   fraction of a second, which doesn't matter for a 5 minute run but does
   matter when the whole run is 21 s. Amdahl's Law doesn't include this because
   it gets bigger the more workers you have instead of staying the same.
3. **Different nodes.** Every job ran on whatever node was free, and the nodes
   are shared with other people's jobs. That's why the 1-core times varied so
   much and why I got the "better than ideal" speedups at 2-8 cores.
4. **Communication and memory bandwidth weren't really a problem.** The workers
   never talk to each other and the program barely uses any memory like i said before,
   so those didn't slow it down. I/O doesn't matter much either since each job
   only writes one small CSV at the end.

**Conclusion.** Counting primes is really parallel and my speedup stayed
close to ideal all the way to 32 cores. What actually held it back wasn't the
serial code inside my program, since that's almost nothing. It was the startup
costs and the workers waiting at the end because some chunks take longer than
others. Both of those matter less the bigger the problem is. Even more and smaller chunks, or giving out the most expensive chunks before the lower ones, would probably help with the load imbalance.
