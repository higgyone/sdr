"""Tests for sdrlib.dsp using signals with known answers.   pytest tests/test_dsp.py -v"""

import numpy as np

from sdrlib import dsp


def test_power_db_of_known_amplitude():
    x = np.full(10, 0.1 + 0j, dtype=np.complex64)  # |x|^2 = 0.01 -> -20 dB
    np.testing.assert_allclose(dsp.power_db(x), -20.0, atol=1e-3)


def test_power_db_handles_zero():
    assert np.all(np.isfinite(dsp.power_db(np.zeros(4, np.complex64))))


def test_power_spectrum_finds_tone(tone):
    samples, rate, offset = tone
    centre = 433.92e6
    freqs, psd = dsp.power_spectrum(samples, rate, center_freq=centre, fft_size=4096)
    assert len(freqs) == len(psd) == 4096
    assert np.all(np.diff(freqs) > 0), "frequencies should run low to high"
    peak = freqs[np.argmax(psd)]
    assert abs(peak - (centre + offset)) < rate / 4096 * 2


def test_spectrogram_shape_and_ook_timing(ook):
    samples, rate, bits, bd = ook
    times, freqs, sxx = dsp.spectrogram(samples, rate, fft_size=100)
    assert sxx.shape == (len(times), 100)
    assert len(freqs) == 100
    # Energy per row should be high during 1-bits and low during 0-bits.
    row_power = sxx.max(axis=1)
    first_bit_rows = times < bd
    second_bit_rows = (times >= bd) & (times < 2 * bd - 100 / rate)
    assert row_power[first_bit_rows].mean() > row_power[second_bit_rows].mean() + 20
