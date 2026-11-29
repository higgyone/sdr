"""Signal-processing building blocks.

All of these are yours. They're small, but each is a core SDR idea, so
it's worth understanding them properly rather than copy-pasting.
tests/test_dsp.py checks them with synthetic signals where the right
answer is known.
"""

from __future__ import annotations

import numpy as np


def power_db(samples: np.ndarray) -> np.ndarray:
    """Instantaneous power of each sample, in dB.

    TODO (you): power = |x|^2 = I^2 + Q^2. Convert with 10*log10.
    Add a tiny epsilon (e.g. 1e-20) before the log. Why?

    For the garage door remote (on/off keying) this alone, plotted over
    time, will show you the bits.
    """
    raise NotImplementedError("power_db")


def power_spectrum(
    samples: np.ndarray,
    sample_rate: float,
    center_freq: float = 0.0,
    fft_size: int = 4096,
) -> tuple[np.ndarray, np.ndarray]:
    """Average power spectrum: which frequencies have energy.

    Returns ``(freqs_hz, psd_db)``, both length fft_size, with freqs in
    absolute Hz (center_freq added) running low to high.

    TODO (you):
      1. Chop ``samples`` into blocks of fft_size (drop the leftover).
      2. Multiply each block by a window (np.hanning). Try it with and
         without later and look at the difference.
      3. FFT each block (np.fft.fft works on 2-D arrays along an axis).
      4. |X|^2, average across blocks, convert to dB.
      5. np.fft.fftshift so negative frequencies come first.
      6. Build the matching frequency axis: np.fft.fftfreq + fftshift,
         then add center_freq.

    Complex IQ is why there ARE negative frequencies: you see the band
    from center_freq - rate/2 to center_freq + rate/2.
    """
    raise NotImplementedError("power_spectrum")


def spectrogram(
    samples: np.ndarray,
    sample_rate: float,
    fft_size: int = 1024,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Spectrum over time (a waterfall).

    Returns ``(times_s, freqs_hz, sxx_db)`` with sxx_db shaped
    (num_blocks, fft_size). freqs are relative to centre (baseband).

    TODO (you): same steps as power_spectrum but DON'T average across
    blocks: each block becomes one row. times_s is the start time of each
    block (block index * fft_size / sample_rate).

    (scipy.signal.spectrogram exists. Write your own first, then compare.)
    """
    raise NotImplementedError("spectrogram")
