# Crack 128 Big Numbers v7 — Chunk-GCD Brent Factorer (Python)

[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/arayautis/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/arayautis/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

Entry for the make.fun bounty "Crack 128 Big Numbers: Fastest Python
Factorer": `main.py` (Python 3.13, standard library only) reads the single
`/input/<id>.in` — N (1–128) then N integers X (2 ≤ X ≤ 2^62 − 1) — and
writes `/output/<id>.out` with the prime factors of each X in
non-decreasing order, single-space separated, one line per X. Least CPU
time wins among entries passing every hidden test under 0.75 s.

## Approach (v7)

- **Chunked primorial-GCD strip**: primes below 1000 are packed into three
  ~512-bit primorial chunks. One C-level `gcd` per chunk replaces 168
  Python trial divisions; only primes dividing a chunk gcd are divided
  out, with multiplicity. (Extending the strip to 3,000/10,000/30,000 and
  single huge primorials were benchmarked and were slower end-to-end.)
- **Size-tiered deterministic Miller–Rabin**: bases (2, 7, 61) below
  4,759,123,141, (2, 3, 5, 7, 11) below 2,152,302,898,747, and the known
  7-base set (2, 325, 9375, 28178, 450775, 9780504, 1795265022) that
  decides every n < 2^64 above that — so strong pseudoprimes to small
  bases and Carmichael numbers are still split. A remainder below 1000²
  with no small factor is prime outright.
- **Batched Pollard–Brent**: Brent cycle search, product of differences
  accumulated sign-free and one `gcd` every 128 steps (64/256/512,
  no-mod sub-batches, `math.prod` accumulation and 4× unrolling were all
  benchmarked slower or equal). Deterministic start/polynomial ladder, so
  repeated runs write identical bytes.
- **Perfect-square fast path** (`isqrt`) for prime squares, and a
  duplicate-X cache.

## Local benchmark

In-process factoring time (median of 20, this machine; Python start
excluded), all four public examples byte-identical to the kit reference:

| case | numbers | median |
| --- | ---: | ---: |
| ex1-brief | 3 | 16.2 ms |
| ex2-edges | 15 | 62.2 ms |
| p1-practice | 89 | 63.7 ms |
| p2-full | 128 | 54.3 ms |

Also fuzz-checked against brute force for 3,000 random values below 10⁷
and against constructed products of known primes, prime powers, 2^62 − 1,
2^61, 3^39 and published strong pseudoprimes (2047, 3215031751,
3825123056546413051).

## Run

```sh
python3 main.py < sample.txt   # local stdin fallback
```

On the graders it reads `/input/<id>.in` and writes `/output/<id>.out`
as the brief requires. MIT licensed.
