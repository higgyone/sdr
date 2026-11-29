"""Shared test fixtures: synthetic signals where we know the right answer."""

import numpy as np
import pytest


def make_tone(freq_offset_hz, sample_rate, n, amplitude=0.5):
    """A pure complex tone: exp(j*2*pi*f*t). Its spectrum is one spike at f."""
    t = np.arange(n) / sample_rate
    return (amplitude * np.exp(2j * np.pi * freq_offset_hz * t)).astype(np.complex64)


def make_ook(bits, bit_duration_s, freq_offset_hz, sample_rate, noise=0.01, seed=0):
    """On-off keying, as used by many simple remotes: carrier on for 1, off for 0."""
    spb = int(round(bit_duration_s * sample_rate))
    envelope = np.repeat(np.asarray(bits, dtype=np.float32), spb)
    carrier = make_tone(freq_offset_hz, sample_rate, envelope.size, amplitude=0.5)
    rng = np.random.default_rng(seed)
    n = (rng.standard_normal(envelope.size) + 1j * rng.standard_normal(envelope.size)) * noise
    return (carrier * envelope + n).astype(np.complex64)


@pytest.fixture
def tone():
    """(samples, sample_rate, offset_hz): 100 kHz tone at 1 MS/s."""
    rate, off = 1e6, 100e3
    return make_tone(off, rate, 65536), rate, off


@pytest.fixture
def ook():
    """(samples, sample_rate, bits, bit_duration)."""
    rate, bits, bd = 1e6, [1, 0, 1, 1, 0, 0, 1, 0], 500e-6
    return make_ook(bits, bd, 50e3, rate), rate, bits, bd
