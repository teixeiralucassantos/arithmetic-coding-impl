import math
import random
import string
from collections import Counter
from fractions import Fraction

from arithmetic_coding_impl import decode, encode
from arithmetic_coding_impl.arithmetic_coding import _build_ranges


def _interval_width(text):
    """Replays the encoding narrowing to get the final interval
    width directly - its -log2 is the message's true information
    content in bits, unlike a Fraction's own .denominator, which
    depends on arithmetic coincidences rather than compressibility."""
    freqs = dict(Counter(text))
    ranges = _build_ranges(freqs)
    low, high = Fraction(0), Fraction(1)
    for char in text:
        width = high - low
        symbol_low, symbol_high = ranges[char]
        high = low + width * symbol_high
        low = low + width * symbol_low
    return high - low


class TestRoundTrip:
    def test_round_trips_various_strings(self):
        test_strings = ["", "a", "aaaa", "abc", "abracadabra",
                         "the quick brown fox", "mississippi"]
        for text in test_strings:
            value, frequencies, length = encode(text)
            assert decode(value, frequencies, length) == text

    def test_round_trips_a_single_repeated_symbol(self):
        value, frequencies, length = encode("zzzzz")
        assert decode(value, frequencies, length) == "zzzzz"


class TestRandomStressRoundTrip:
    def test_round_trips_many_random_strings_across_alphabets(self):
        """The core correctness property: whatever gets encoded
        must decode back to exactly the original string, across
        many random lengths and alphabet sizes."""
        rng = random.Random(0)
        for _trial in range(100):
            length = rng.randint(0, 50)
            alphabet = rng.choice(["ab", "abc", string.ascii_lowercase])
            text = "".join(rng.choice(alphabet) for _ in range(length))
            value, frequencies, text_length = encode(text)
            assert decode(value, frequencies, text_length) == text


class TestCompressionReflectsEntropy:
    def test_a_skewed_distribution_needs_fewer_bits_than_a_uniform_one(self):
        """The defining property of arithmetic coding: the final
        interval's width directly gives the information content
        (-log2(width) bits). A skewed symbol distribution should
        compress to a narrower information content than a uniform
        one of the same length and alphabet size."""
        skewed = "a" * 90 + "b" * 10
        uniform = "ab" * 50

        bits_skewed = -math.log2(float(_interval_width(skewed)))
        bits_uniform = -math.log2(float(_interval_width(uniform)))

        assert bits_skewed < bits_uniform
