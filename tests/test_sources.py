"""Tests for FileSource (no radio needed).   pytest tests/test_sources.py -v"""

import numpy as np

from sdrlib import iq_file
from sdrlib.sources import FileSource, open_source


def _write(tmp_path, n=1000):
    x = np.arange(n).astype(np.complex64)
    iq_file.save_iq(tmp_path / "rec", x, 2e6, 433.92e6)
    return x


def test_filesource_metadata(tmp_path):
    _write(tmp_path)
    with FileSource(tmp_path / "rec") as src:
        assert src.sample_rate == 2e6
        assert src.center_freq == 433.92e6


def test_filesource_reads_in_chunks(tmp_path):
    x = _write(tmp_path)
    with open_source(str(tmp_path / "rec")) as src:
        a, b = src.read(300), src.read(300)
    np.testing.assert_array_equal(np.concatenate([a, b]), x[:600])


def test_filesource_end_of_file(tmp_path):
    _write(tmp_path, n=100)
    with FileSource(tmp_path / "rec") as src:
        assert len(src.read(80)) == 80
        assert len(src.read(80)) == 20
        assert len(src.read(80)) == 0


def test_filesource_loop(tmp_path):
    x = _write(tmp_path, n=100)
    with FileSource(tmp_path / "rec", loop=True) as src:
        src.read(80)
        got = src.read(40)
    np.testing.assert_array_equal(got, np.concatenate([x[80:], x[:20]]))
