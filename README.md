# arithmetic-coding-impl

Arithmetic coding - built entirely from scratch - encodes an entire
message as a single fraction inside `[0, 1)`, narrowing the
interval once per symbol so more probable symbols narrow it less,
representing more probable messages with a wider (cheaper) final
interval.

## Decisions worth knowing

- **Exact `Fraction` arithmetic, not finite-precision integers**:
  a real production codec renormalizes a fixed-width integer range
  as it fills up. This project instead uses Python's exact
  `fractions.Fraction`, trading that renormalization machinery for
  a much simpler implementation that stays exact regardless of
  message length.
- **Narrowing the interval**: each symbol owns a proportional slice
  of `[0, 1)` from a cumulative frequency table; encoding narrows
  `[low, high)` to that slice for every symbol in turn. Any
  fraction inside the final interval uniquely identifies the
  message, since no two distinct messages can ever produce
  overlapping final ranges.
- **Why the decoder needs no dictionary transmitted beyond the
  frequency table**: it replays the identical narrowing, at each
  step checking which symbol's slice of the *current* interval
  contains the encoded value - the same frequency table and
  arithmetic the encoder used.

## Usage

```python
from arithmetic_coding_impl import encode, decode

value, frequencies, length = encode("abracadabra")
decode(value, frequencies, length)   # "abracadabra"
```

## Tests

`pytest` (4 tests, including an entropy-sensitivity check) plus an
end-to-end demo: an English-like sentence and a highly skewed
sensor log, both compared against a naive 8-bits-per-character
baseline.

- `test_a_skewed_distribution_needs_fewer_bits_than_a_uniform_one`
  is the strongest available correctness check - the final
  interval's width directly gives the true information content
  (`-log2(width)` bits), which must be smaller for a skewed symbol
  distribution than a uniform one of the same length.

## Known limitations

- Returns the encoded value as a `Fraction` object, not a packed
  byte stream - a production codec would serialize this to actual
  bits; this project focuses on the interval-narrowing algorithm
  itself, not wire format.
- A Fraction's own `.denominator` after reduction is **not** a
  reliable stand-in for compressed size - it depends on arithmetic
  coincidences in the frequency ratios (verified while writing this
  project: a 90/10 skewed message needed a *larger* raw denominator
  than a 50/50 uniform one of the same length, even though its true
  information content, `-log2(interval width)`, was correctly
  smaller). Always measure compression via the interval width's
  `-log2`, not the Fraction's internal representation.
