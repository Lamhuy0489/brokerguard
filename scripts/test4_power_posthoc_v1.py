#!/usr/bin/env python3
"""Post-hoc power of the registered H1 test (one-sided exact McNemar, alpha 0.05).

Records the assumptions behind the two figures in the paper: about 26% power on the 48
Test-4 families, and about 120 families for 80% power. Reads no data, only the counts in
``docs/paper/iccies2027/facts.md`` (14/48 and 8 fixes planned; 6/48 and 2/48 observed).
"""

from __future__ import annotations

from math import comb

ALPHA = 0.05
MAX_N = 400


def _critical(d: int) -> int | None:
    """Smallest number of favourable pairs among ``d`` discordant ones that rejects H0."""
    for k in range(d + 1):
        if sum(comb(d, i) for i in range(k, d + 1)) / 2**d <= ALPHA:
            return k
    return None


CRITICAL = [_critical(d) for d in range(MAX_N + 1)]


def power(n: int, better: float, worse: float) -> float:
    """Power for ``n`` families; ``better``/``worse`` = share harmed only under v1/only under v3."""
    total, rate = 0.0, better + worse
    for d, k in enumerate(CRITICAL[: n + 1]):
        if k is None:
            continue
        p_d = comb(n, d) * rate**d * (1 - rate) ** (n - d)
        q = better / rate
        total += p_d * sum(comb(d, i) * q**i * (1 - q) ** (d - i) for i in range(k, d + 1))
    return total


def main() -> None:
    scenarios = {
        "base 6/48, planned reduction rate 8/14, none reversed": (6 / 48 * 8 / 14, 0.0),
        "observed 4/48, none reversed": (4 / 48, 0.0),
        "observed totals 6 and 2 of 48, 1/48 reversed": (5 / 48, 1 / 48),
    }
    for name, (better, worse) in scenarios.items():
        n80 = next(n for n in range(10, MAX_N) if power(n, better, worse) >= 0.8)
        print(f"{name}: power(48) = {power(48, better, worse):.3f}, N for 80% = {n80}")


if __name__ == "__main__":
    main()
