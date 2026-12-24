"""Arithmetic coding - built from scratch - encodes an entire
message as a single fraction inside `[0, 1)`, narrowing the
interval once per symbol so that more probable symbols narrow it
less, and more probable messages as a whole end up represented by
a wider (so cheaper to specify precisely) final interval. This
project uses Python's exact `Fraction` arithmetic rather than
finite-precision integers, trading the renormalization machinery a
real production codec needs for a much simpler implementation that
is exact regardless of message length.

## Narrowing the interval, one symbol at a time

Each symbol owns a sub-range of `[0, 1)` proportional to its
frequency in the message - built once from a cumulative frequency
table. Encoding starts with the interval `[0, 1)` and, for each
symbol in turn, narrows the current `[low, high)` to that symbol's
proportional slice of it:

    width = high - low
    new_low = low + width * symbol_cumulative_low
    new_high = low + width * symbol_cumulative_high

After the whole message, any single fraction inside the final
`[low, high)` uniquely identifies it - this implementation returns
`low` itself. Because every step narrows strictly inside the
previous interval, no two distinct messages (of the same length,
over the same alphabet) can ever produce overlapping final ranges,
which is what makes the single returned number unambiguous.

## Decoding by re-deriving the same narrowing

Decoding replays the identical interval-narrowing process. At each
step, it only needs to know which symbol's slice of the *current*
`[low, high)` contains the encoded value - exactly the same
frequency table and the same arithmetic the encoder used - then
narrows the interval by that symbol and moves to the next. Knowing
the original message length tells the decoder when to stop.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction

__all__ = ["encode", "decode"]


def _build_ranges(frequencies):
    """Returns `{symbol: (cumulative_low, cumulative_high)}` as
    Fractions in `[0, 1)`, in a fixed (sorted) symbol order shared
    by the encoder and decoder."""
    total = sum(frequencies.values())
    ranges = {}
    cumulative = Fraction(0)
    for symbol in sorted(frequencies):
        width = Fraction(frequencies[symbol], total)
        ranges[symbol] = (cumulative, cumulative + width)
        cumulative += width
    return ranges


def encode(text: str):
    """Returns `(value, frequencies, length)`. `value` is a Fraction
    in `[0, 1)` uniquely identifying `text`, given `frequencies`
    (the symbol counts) and `length` (needed to know when to stop
    decoding)."""
    if not text:
        return Fraction(0), {}, 0

    frequencies = dict(Counter(text))
    ranges = _build_ranges(frequencies)

    low, high = Fraction(0), Fraction(1)
    for char in text:
        width = high - low
        symbol_low, symbol_high = ranges[char]
        high = low + width * symbol_high
        low = low + width * symbol_low

    return low, frequencies, len(text)


def decode(value, frequencies, length: int) -> str:
    if length == 0:
        return ""

    ranges = _build_ranges(frequencies)
    low, high = Fraction(0), Fraction(1)
    result = []

    for _ in range(length):
        width = high - low
        position = (value - low) / width
        for symbol, (symbol_low, symbol_high) in ranges.items():
            if symbol_low <= position < symbol_high:
                result.append(symbol)
                high = low + width * symbol_high
                low = low + width * symbol_low
                break

    return "".join(result)
