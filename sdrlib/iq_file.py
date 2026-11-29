"""Save and load IQ recordings.

File format
-----------
We use the SigMF convention (https://sigmf.org) because other tools
(inspectrum, Universal Radio Hacker, GNU Radio) can open it directly:

    captures/garage_433M.sigmf-data   raw samples, no header
    captures/garage_433M.sigmf-meta   JSON: sample rate, centre freq, notes...

Samples are stored as interleaved little-endian float32: I0, Q0, I1, Q1, ...
SigMF calls this datatype "cf32_le". In numpy that is exactly ``np.complex64``,
which is what makes reading and writing it short.

The metadata helpers are done for you. The two functions that touch the
sample data (``save_iq`` and ``load_iq``) are yours to write.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

DATATYPE = "cf32_le"
SAMPLE_DTYPE = np.complex64


def base_path(path: str | Path) -> Path:
    """Strip any .sigmf-data / .sigmf-meta / .sigmf suffix.

    Lets every function accept ``captures/foo``, ``captures/foo.sigmf-data``
    or ``captures/foo.sigmf-meta`` and mean the same recording.
    """
    p = Path(path)
    if p.suffix in (".sigmf-data", ".sigmf-meta", ".sigmf"):
        p = p.with_suffix("")
    return p


def data_path(path: str | Path) -> Path:
    return base_path(path).with_suffix(".sigmf-data")


def meta_path(path: str | Path) -> Path:
    return base_path(path).with_suffix(".sigmf-meta")


def write_metadata(
    path: str | Path,
    sample_rate: float,
    center_freq: float,
    description: str = "",
    **extra,
) -> Path:
    """Write the .sigmf-meta JSON next to the data file. (Done for you.)

    ``extra`` keys (e.g. gain=40, hardware="B200") are stored under
    ``global`` with an ``sdr:`` prefix so you can record anything useful.
    """
    meta = {
        "global": {
            "core:datatype": DATATYPE,
            "core:sample_rate": float(sample_rate),
            "core:version": "1.0.0",
            "core:description": description,
            "core:recorder": "higgyone/sdr",
            **{f"sdr:{k}": v for k, v in extra.items()},
        },
        "captures": [
            {
                "core:sample_start": 0,
                "core:frequency": float(center_freq),
                "core:datetime": datetime.now(timezone.utc).isoformat(),
            }
        ],
        "annotations": [],
    }
    out = meta_path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(meta, indent=2))
    return out


def read_metadata(path: str | Path) -> dict:
    """Read a .sigmf-meta file and return a flat, friendly dict. (Done for you.)

    Returns keys: sample_rate, center_freq, datatype, description, plus
    any ``sdr:*`` extras with the prefix removed.
    """
    raw = json.loads(meta_path(path).read_text())
    g = raw["global"]
    cap = raw["captures"][0] if raw.get("captures") else {}
    info = {
        "sample_rate": g["core:sample_rate"],
        "center_freq": cap.get("core:frequency", 0.0),
        "datatype": g["core:datatype"],
        "description": g.get("core:description", ""),
    }
    info.update({k[4:]: v for k, v in g.items() if k.startswith("sdr:")})
    return info


def save_iq(
    path: str | Path,
    samples: np.ndarray,
    sample_rate: float,
    center_freq: float,
    description: str = "",
    **extra,
) -> Path:
    """Save complex samples to ``<path>.sigmf-data`` plus metadata.

    Parameters
    ----------
    samples : 1-D complex array (any complex dtype)
    sample_rate : samples per second, e.g. 2e6
    center_freq : Hz the radio was tuned to, e.g. 433.92e6

    Returns the path of the .sigmf-data file.

    TODO (you):
      1. Make sure ``samples`` is SAMPLE_DTYPE (np.complex64). Think about
         why: a B200 gives complex64, but numpy maths often produces
         complex128, which would double the file size and break the format.
      2. Write the raw bytes to ``data_path(path)``. Look at
         ``ndarray.tofile``. Create the parent folder if needed.
      3. Call ``write_metadata(...)`` with the same arguments.
      4. Return the data path.
    """
    raise NotImplementedError("save_iq: your first job, see docstring")


def load_iq(
    path: str | Path,
    offset: int = 0,
    count: int = -1,
) -> tuple[np.ndarray, dict]:
    """Load samples (and metadata) from a recording.

    Parameters
    ----------
    offset : first sample to read (in samples, not bytes)
    count  : number of samples to read, -1 = all the rest

    Returns ``(samples, meta)`` where samples is a complex64 array and
    meta is the dict from ``read_metadata``.

    TODO (you):
      1. Read the metadata and check meta["datatype"] == DATATYPE.
      2. Read the samples with ``np.fromfile``. It has ``dtype``, ``count``
         and ``offset`` arguments. Careful: its ``offset`` is in BYTES.
         How many bytes is one complex64 sample?
      3. Return (samples, meta).

    Why offset/count matter: a 10 s capture at 2 MS/s is 160 MB. Later you
    will want to load just the bit around a button press.
    """
    raise NotImplementedError("load_iq: see docstring")


def num_samples(path: str | Path) -> int:
    """How many samples are in a recording, without loading it.

    TODO (you): file size in bytes / bytes per sample. ``Path.stat().st_size``
    and ``np.dtype(SAMPLE_DTYPE).itemsize`` will help.
    """
    raise NotImplementedError("num_samples: see docstring")
