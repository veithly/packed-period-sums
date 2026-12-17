# Packed Period Sums

Build a weighted timeline from recurring events without visiting every occurrence.
Recover half-open interval sums and the location of any unit of mass. Python 3.10+
and the standard library only. Copy `packed_period_sums.py` into your project.

For example, a machine ships two items every third hour from hour zero.
Another ships one item every second hour starting at hour one.

    >>> from packed_period_sums import PeriodSums
    >>> p = PeriodSums(8, [(0, 3, 2), (1, 2, 1)])
    >>> p.total
    10
    >>> [p.window(t, t+1) for t in range(8)]
    [2, 1, 0, 3, 0, 1, 2, 1]
    >>> p.prefix(4), p.window(2, 7)
    (6, 6)
    >>> p.select(5), p.select(6)
    (3, 5)
    >>> bin(p.above(6))
    '0b11100000'

All arguments are nonnegative integers (not booleans). Each triple is
`(first, step, weight)`; the step must be positive. Intervals never wrap.
Coincident contributions add. Selection is zero-based, so a slot with three
items occupies three consecutive indices. Bit t of `above(q)` is one if the
total through and including t is greater than q.

## How it works

Choose a power-of-two base B so that B minus one exceeds the total mass.
Each stream is a shifted finite geometric series in base B, built by integer
division. Because even the total is smaller than one digit, there is no carry
between times. Taking the low t digits modulo B minus one yields the sum of
those digits exactly. Selection uses binary search on this monotone sum.

Space is proportional to the horizon times the digit width in bits, plus the
active stream descriptors. Big-integer operations are not constant time.
This is intended for bounded, dense schedules, not enormous sparse horizons.
Do not use untrusted input sizes without limits.

## Tests

    python -m unittest
    python -m doctest README.md
