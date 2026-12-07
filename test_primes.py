# written by Claude and modified by ELeanor Conner

"""Tests for prime_number_counter.py. Run with: python -m pytest"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from prime_number_counter import (count_parallel, count_primes, count_serial,
                                  is_prime, make_chunks)


def test_is_prime_small_numbers():
    primes = [2, 3, 5, 7, 11, 13, 97]
    not_primes = [0, 1, 4, 9, 25, 49, 100]
    assert all(is_prime(n) for n in primes)
    assert not any(is_prime(n) for n in not_primes)


def test_make_chunks_covers_range_exactly():
    assert make_chunks(10, 4) == [(0, 4), (4, 8), (8, 10)]


def test_known_prime_count():
    assert count_primes(0, 1_000_000) == 78_498


def test_serial_and_parallel_agree():
    chunks = make_chunks(200_000, 10_000)
    assert count_serial(chunks) == count_parallel(chunks, 2) == 17_984