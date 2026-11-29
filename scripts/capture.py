"""Record IQ from the B200 to a SigMF file.   (Radio laptop.)

    python -m scripts.capture --freq 433.92e6 --rate 2e6 --gain 40 --seconds 5 \
        --out captures/garage_433M --note "remote button A, 1 m away"

Then copy captures/garage_433M.sigmf-* to the coding laptop (USB / cloud
folder; they're git-ignored on purpose) and open them with scripts/view.py.

The argument parsing is done. main() is a short list of TODOs that glue
together pieces you write in sdrlib.
"""

from __future__ import annotations

import argparse


def parse_args(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--freq", type=float, required=True,
                   help="centre frequency in Hz, e.g. 433.92e6")
    p.add_argument("--rate", type=float, default=2e6,
                   help="sample rate in samples/s (default 2e6)")
    p.add_argument("--gain", type=float, default=40.0,
                   help="RX gain in dB, B200 range 0-76 (default 40)")
    p.add_argument("--seconds", type=float, default=5.0,
                   help="how long to record (default 5)")
    p.add_argument("--out", required=True,
                   help="output path without extension, e.g. captures/test")
    p.add_argument("--note", default="",
                   help="free-text description stored in the metadata")
    p.add_argument("--device", default="b200",
                   help='UHD device args, e.g. "serial=XXXX" (default b200)')
    return p.parse_args(argv)


def main(argv=None) -> None:
    args = parse_args(argv)

    # TODO (you):
    # 1. Work out how many samples you need from --seconds and --rate.
    #    Print it, and the file size it will make (8 bytes per sample).
    #    Sanity check: 5 s at 2 MS/s is 80 MB.
    #
    # 2. Open the radio with sdrlib.sources.open_source(args.device, ...)
    #    inside a `with` block.
    #
    # 3. Throw away the first ~0.1 s of samples (src.read(...)). The
    #    B200's tuning and gain take a moment to settle, and the start of
    #    a capture often has a DC spike/transient you don't want.
    #
    # 4. Read the real capture with src.read(n).
    #
    # 5. Save with sdrlib.iq_file.save_iq(...). Use src.sample_rate and
    #    src.center_freq (what the radio actually did), not args.*. Store
    #    gain, hardware="B200" and the note as extras.
    #
    # 6. Print where it was saved, and quick stats: peak |x| (if it's
    #    close to 1.0 the ADC is clipping, so lower the gain) and mean power in dB.
    raise NotImplementedError("capture.main: see the TODO list")


if __name__ == "__main__":
    main()
