"""Tests for sdrlib.iq_file.   Run:  pytest tests/test_iq_file.py -v"""

import numpy as np

from sdrlib import iq_file


def test_paths_accept_any_suffix(tmp_path):  # passes already
    for p in ("rec", "rec.sigmf-data", "rec.sigmf-meta"):
        assert iq_file.data_path(tmp_path / p) == tmp_path / "rec.sigmf-data"


def test_metadata_roundtrip(tmp_path):  # passes already
    iq_file.write_metadata(tmp_path / "rec", 2e6, 433.92e6, "hello", gain=40)
    m = iq_file.read_metadata(tmp_path / "rec")
    assert m["sample_rate"] == 2e6
    assert m["center_freq"] == 433.92e6
    assert m["description"] == "hello"
    assert m["gain"] == 40


def test_save_then_load_roundtrip(tmp_path, tone):
    samples, rate, _ = tone
    iq_file.save_iq(tmp_path / "rec", samples, rate, 433.92e6)
    loaded, meta = iq_file.load_iq(tmp_path / "rec")
    assert loaded.dtype == np.complex64
    np.testing.assert_array_equal(loaded, samples)
    assert meta["sample_rate"] == rate


def test_save_converts_complex128(tmp_path):
    x = np.ones(100, dtype=np.complex128)
    out = iq_file.save_iq(tmp_path / "rec", x, 1e6, 0)
    assert out.stat().st_size == 100 * 8  # complex64 = 2 x float32 = 8 bytes


def test_load_with_offset_and_count(tmp_path):
    x = np.arange(1000).astype(np.complex64)
    iq_file.save_iq(tmp_path / "rec", x, 1e6, 0)
    part, _ = iq_file.load_iq(tmp_path / "rec", offset=100, count=50)
    np.testing.assert_array_equal(part, x[100:150])


def test_num_samples(tmp_path):
    iq_file.save_iq(tmp_path / "rec", np.zeros(1234, np.complex64), 1e6, 0)
    assert iq_file.num_samples(tmp_path / "rec") == 1234
