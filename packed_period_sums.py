"""Finite, weighted periodic schedules as packed nonnegative integer lanes."""

from dataclasses import dataclass
from typing import Iterable


def _natural(x: int) -> int:
    if type(x) is not int:
        raise TypeError("expected an integer")
    if x < 0:
        raise ValueError("negative arguments are not supported")
    return x


@dataclass(frozen=True, init=False, slots=True)
class PeriodSums:
    """Each (first, step, weight) contributes weight every step until size.

    Overlaps add. Time intervals are half-open, and select is zero-based.
    """

    size: int
    total: int
    _width: int
    _lanes: int

    def __init__(self, size: int, streams: Iterable[tuple[int, int, int]]):
        _natural(size)
        active = []
        total = 0
        for first, step, weight in streams:
            _natural(first)
            _natural(step)
            _natural(weight)
            if step == 0:
                raise ValueError("zero period")
            if first >= size or weight == 0:
                continue
            count = (size - 1 - first) // step + 1
            active.append((first, step, count, weight))
            total += weight * count
        # Force the modulus B-1 strictly above the sum, even at powers of two minus one.
        width = (total + 1).bit_length()
        lanes = 0
        for first, step, count, weight in active:
            stride = width * step
            pattern = 1 if count == 1 else ((1 << (stride*count)) - 1) // ((1 << stride) - 1)
            lanes += (pattern * weight) << (width*first)
        object.__setattr__(self, "size", size)
        object.__setattr__(self, "total", total)
        object.__setattr__(self, "_width", width)
        object.__setattr__(self, "_lanes", lanes)

    def prefix(self, stop: int) -> int:
        """Sum on [0, stop)."""
        if _natural(stop) > self.size:
            raise IndexError(stop)
        if not self.total or not stop:
            return 0
        if stop == self.size:
            return self.total
        return (self._lanes & ((1 << (self._width*stop)) - 1)) % ((1 << self._width) - 1)

    def window(self, start: int, stop: int) -> int:
        """Sum on [start, stop)."""
        if _natural(start) > _natural(stop):
            raise ValueError("reversed interval")
        return self.prefix(stop) - self.prefix(start)

    def select(self, index: int) -> int:
        """Position of the zero-based unit of mass, counting repeats."""
        if _natural(index) >= self.total:
            raise IndexError(index)
        lo, hi = 0, self.size
        while lo + 1 < hi:
            mid = (lo + hi) // 2
            if self.prefix(mid) <= index:
                lo = mid
            else:
                hi = mid
        return lo

    def above(self, threshold: int) -> int:
        """Return a bitmask of positions with cumulative mass strictly above threshold."""
        if _natural(threshold) >= self.total:
            return 0
        first = self.select(threshold)
        return ((1 << (self.size-first)) - 1) << first
