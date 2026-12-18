"""Crack 128 Big Numbers v7: chunked primorial-GCD strip + deterministic
7-base Miller-Rabin (<2^64) + batched Pollard-Brent (gcd every 128 steps,
sign-free product accumulation), perfect-square fast path, duplicate cache.

Reads the single /input/<id>.in, writes /output/<id>.out: prime factors of
each X in non-decreasing order, single-space separated, one line per X.
"""
from math import gcd, isqrt
from os import listdir

# Primes below 1000, split into primorial chunks. gcd(n, chunk) is one C
# call; a chunk that shares nothing costs far less than 168 Python mods.
_PRIMES = (
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67,
    71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149,
    151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229,
    233, 239, 241, 251, 257, 263, 269, 271, 277, 281, 283, 293, 307, 311, 313,
    317, 331, 337, 347, 349, 353, 359, 367, 373, 379, 383, 389, 397, 401, 409,
    419, 421, 431, 433, 439, 443, 449, 457, 461, 463, 467, 479, 487, 491, 499,
    503, 509, 521, 523, 541, 547, 557, 563, 569, 571, 577, 587, 593, 599, 601,
    607, 613, 617, 619, 631, 641, 643, 647, 653, 659, 661, 673, 677, 683, 691,
    701, 709, 719, 727, 733, 739, 743, 751, 757, 761, 769, 773, 787, 797, 809,
    811, 821, 823, 827, 829, 839, 853, 857, 859, 863, 877, 881, 883, 887, 907,
    911, 919, 929, 937, 941, 947, 953, 967, 971, 977, 983, 991, 997,
)


def _chunks():
    out, cur, bits = [], 1, 0
    start = 0
    for i, p in enumerate(_PRIMES):
        cur *= p
        bits += p.bit_length()
        if bits >= 512:
            out.append((cur, _PRIMES[start:i + 1]))
            cur, bits, start = 1, 0, i + 1
    if start < len(_PRIMES):
        out.append((cur, _PRIMES[start:]))
    return tuple(out)


_CHUNKS = _chunks()
_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def _is_prime(n):
    # Deterministic bases by size; the 7-base set decides every n < 2^64.
    # n is odd with no prime factor below 1000.
    if n < 4759123141:
        bases = (2, 7, 61)
    elif n < 2152302898747:
        bases = (2, 3, 5, 7, 11)
    else:
        bases = _BASES
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in bases:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _brent(n):
    # Pollard rho, Brent cycle search, product of differences batched
    # 128 steps per gcd. Deterministic start/polynomial ladder.
    c = 1
    while True:
        y, r, q, g = 2, 1, 1, 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                m = r - k
                if m > 128:
                    m = 128
                for _ in range(m):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += m
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def _factor(n, out):
    # Strip small primes chunk by chunk; only primes dividing the chunk
    # gcd are trial-divided (with multiplicity).
    for chunk, primes in _CHUNKS:
        if n == 1:
            return
        if gcd(n, chunk) == 1:
            continue
        for p in primes:
            if n % p == 0:
                n //= p
                out.append(p)
                while n % p == 0:
                    n //= p
                    out.append(p)
                if n == 1:
                    return
    if n == 1:
        return
    _split(n, out)


def _split(n, out):
    # n has no prime factor below 1000; below 1000^2 it must be prime.
    if n < 1000000:
        out.append(n)
        return
    r = isqrt(n)
    if r * r == n:
        _factor(r, out)
        _factor(r, out)
        return
    if _is_prime(n):
        out.append(n)
        return
    d = _brent(n)
    _factor(d, out)
    _factor(n // d, out)


def main():
    try:
        name = listdir("/input")[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
    except Exception:
        from sys import stdin
        data = stdin.buffer.read()
        name = None
    nums = list(map(int, data.split()))
    cache = {}
    lines = []
    for x in nums[1:1 + nums[0]]:
        line = cache.get(x)
        if line is None:
            out = []
            _factor(x, out)
            out.sort()
            line = " ".join(map(str, out))
            cache[x] = line
        lines.append(line)
    text = "\n".join(lines) + "\n"
    if name is None:
        from sys import stdout
        stdout.write(text)
    else:
        with open("/output/" + name[:-3] + ".out", "w") as f:
            f.write(text)


main()
