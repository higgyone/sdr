"""Look at a recording.   (Either laptop.)

    python -m scripts.view captures/garage_433M
    python -m scripts.view captures/garage_433M --start 1.2 --length 0.5

Shows three plots stacked:
  1. power vs time       -> when did something transmit? (button presses)
  2. spectrogram         -> at what frequency, and how did it change?
  3. average spectrum    -> where exactly is the carrier?

The CLI is done. The plotting is yours, using the functions you write in
sdrlib.dsp.
"""

from __future__ import annotations

import argparse


def parse_args(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("path", help="recording, with or without .sigmf-data")
    p.add_argument("--start", type=float, default=0.0,
                   help="start time in seconds (default 0)")
    p.add_argument("--length", type=float, default=None,
                   help="seconds to show (default: whole file)")
    p.add_argument("--fft", type=int, default=1024,
                   help="FFT size for the spectrogram (default 1024)")
    p.add_argument("--save", default=None,
                   help="save the figure to this PNG instead of showing it")
    return p.parse_args(argv)


def main(argv=None) -> None:
    args = parse_args(argv)

    # TODO (you):
    # 1. Read the metadata first (iq_file.read_metadata) to get the
    #    sample rate, then convert --start/--length (seconds) into
    #    offset/count (samples) and call iq_file.load_iq.
    #    Print a one-line summary: centre freq in MHz, rate, duration, note.
    #
    # 2. fig, axes = plt.subplots(3, 1, figsize=(12, 9))
    #
    # 3. Top: dsp.power_db(samples) against a time axis in seconds.
    #    For long files that's millions of points; plotting every Nth one
    #    (samples[::N]) is fine for a first look.
    #
    # 4. Middle: dsp.spectrogram(...). Show it with axes[1].imshow(...) or
    #    pcolormesh. Put time on x and frequency on y (you'll need to
    #    transpose), use aspect="auto", and set `extent` so the axes are in
    #    seconds and MHz rather than array indices.
    #
    # 5. Bottom: dsp.power_spectrum(...) against frequency in MHz.
    #
    # 6. Label every axis with units. plt.tight_layout(), then either
    #    fig.savefig(args.save) or plt.show().
    #
    # Expect a spike exactly at the centre frequency on a B200 even with
    # nothing transmitting. That's DC offset / LO leakage, not your signal.
    # A common trick is to tune 100-200 kHz off your target so the real
    # signal sits beside the spike instead of under it.
    raise NotImplementedError("view.main: see the TODO list")


if __name__ == "__main__":
    main()
