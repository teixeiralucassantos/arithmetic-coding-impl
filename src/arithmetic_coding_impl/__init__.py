"""Arithmetic coding for near-entropy-optimal compression, built from scratch."""

from .arithmetic_coding import decode, encode

__version__ = "0.1.0"

__all__ = ["encode", "decode"]
