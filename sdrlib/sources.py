"""Where samples come from.

The point of this module: every later script (spectrum viewer, OOK
demodulator for the garage door, Zigbee decoder...) asks a *SampleSource*
for samples and doesn't care whether they come from the B200 or a file.
That's what lets you write and test code on the coding laptop using
recordings, then run the exact same code live on the radio laptop.

    with open_source("b200", center_freq=433.92e6, sample_rate=2e6, gain=40) as src:
        chunk = src.read(65536)

    with open_source("captures/garage_433M") as src:
        chunk = src.read(65536)

``open_source`` and the base class are done. ``FileSource`` and
``B200Source`` are yours to fill in. Do FileSource first: it needs no
hardware and the tests in tests/test_sources.py tell you when it works.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

import numpy as np

from sdrlib import iq_file


class SampleSource(ABC):
    """Common interface. (Done for you.)

    Every source has ``sample_rate`` and ``center_freq`` attributes (floats,
    Hz) and a ``read(n)`` method returning a complex64 array.
    """

    sample_rate: float
    center_freq: float

    @abstractmethod
    def read(self, n: int) -> np.ndarray:
        """Return up to ``n`` complex64 samples.

        Fewer than ``n`` (possibly 0) means a file source hit the end.
        A live source should always return exactly ``n``.
        """

    def close(self) -> None:
        """Release the device / file. Override if there's anything to release."""

    # Lets you write `with open_source(...) as src:` so close() always runs,
    # even if your code crashes halfway through.
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


class FileSource(SampleSource):
    """Read samples from a SigMF recording, chunk by chunk."""

    def __init__(self, path: str | Path, loop: bool = False):
        """
        TODO (you):
          1. Store the path. Read the metadata (iq_file.read_metadata) and
             set self.sample_rate and self.center_freq from it.
          2. Keep a read position (in samples), starting at 0.
          3. Store ``loop`` (when True, read() wraps to the start at the
             end of the file; handy for feeding a live-style viewer).
          4. Store the total length (iq_file.num_samples).
        """
        raise NotImplementedError("FileSource.__init__")

    def read(self, n: int) -> np.ndarray:
        """
        TODO (you):
          1. Use iq_file.load_iq(path, offset=position, count=n).
          2. Advance the position by however many samples you actually got.
          3. If loop is True and you got fewer than n, go back to 0 and read
             the remainder (np.concatenate). Without loop, just return the
             short (or empty) array.
        """
        raise NotImplementedError("FileSource.read")


class B200Source(SampleSource):
    """Live samples from the Ettus B200 via UHD's Python bindings.

    Only works on the radio laptop. ``uhd`` is imported inside __init__ so
    that merely importing this module works on the coding laptop.
    """

    def __init__(
        self,
        center_freq: float,
        sample_rate: float,
        gain: float = 40.0,
        device_args: str = "type=b200",
        antenna: str = "RX2",
    ):
        """
        TODO (you), in this order:
          1. ``import uhd`` here (not at the top of the file). Why?
          2. Create the device: ``uhd.usrp.MultiUSRP(device_args)``.
          3. Configure channel 0: ``set_rx_rate``, ``set_rx_freq`` (takes a
             ``uhd.types.TuneRequest``), ``set_rx_gain``, ``set_rx_antenna``.
          4. Read the values back with ``get_rx_rate(0)`` / ``get_rx_freq(0)``
             and store THOSE in self.sample_rate / self.center_freq. The
             radio may not give you exactly what you asked for, and your
             metadata should record what really happened. Print both.
          5. Make an RX streamer: ``uhd.usrp.StreamArgs("fc32", "sc16")``,
             set ``.channels = [0]``, then ``get_rx_stream(...)``.
             "fc32" = what Python gets (complex64), "sc16" = what goes over
             USB (16-bit ints, half the bandwidth).
          6. Start continuous streaming with a ``uhd.types.StreamCMD`` in
             ``uhd.types.StreamMode.start_cont`` mode, ``stream_now = True``.
          7. Create one reusable ``uhd.types.RXMetadata()`` for recv().

        Shortcut if you want to see samples first: MultiUSRP has
        ``recv_num_samps(n, freq, rate, [0], gain)`` which does all of the
        above in one call. Fine for a first test, but it re-tunes every call,
        so come back and do it properly.
        """
        raise NotImplementedError("B200Source.__init__")

    def read(self, n: int) -> np.ndarray:
        """
        TODO (you):
          ``streamer.recv(buffer, metadata)`` fills at most
          ``streamer.get_max_num_samps()`` samples per call, so you need a
          loop that keeps calling it until you have n samples.

          - Allocate the output array once: np.empty(n, dtype=np.complex64).
          - recv wants a 2-D buffer shaped (channels, samples).
          - After every recv, check ``metadata.error_code``. An "overflow"
            ('O' printed in the console) means your Python was too slow and
            samples were dropped. Count them and warn, don't crash.
        """
        raise NotImplementedError("B200Source.read")

    def close(self) -> None:
        """
        TODO (you): send a StreamCMD with StreamMode.stop_cont so the B200
        stops streaming cleanly.
        """
        raise NotImplementedError("B200Source.close")


def open_source(spec: str, **kwargs) -> SampleSource:
    """Pick a source from a string. (Done for you.)

    ``"b200"`` (or anything starting with "type=" / "serial=") opens the
    radio, passing kwargs to B200Source. Anything else is treated as a
    recording path and opened with FileSource.
    """
    if spec.lower() == "b200":
        return B200Source(**kwargs)
    if spec.startswith(("type=", "serial=")):
        return B200Source(device_args=spec, **kwargs)
    return FileSource(spec, **kwargs)
