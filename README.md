# sdr

Python tools for capturing and analysing IQ recordings from an Ettus B200.

## Layout

```
sdrlib/            shared library
  iq_file.py       save/load recordings (SigMF: .sigmf-data + .sigmf-meta)
  sources.py       B200Source / FileSource behind one read(n) interface
  dsp.py           power, spectrum, spectrogram
scripts/
  check_setup.py   environment and device check
  capture.py       B200 -> recording
  view.py          plot a recording
tests/             pytest suite
captures/          recordings (git-ignored)
docs/NEXT_STEPS.md implementation order
```

Functions that raise `NotImplementedError` are still to be written; each
has a TODO list in its docstring.

## Working with and without the radio

Everything reads samples through a `SampleSource`, so analysis code runs
the same on a recording as on the live B200. Only `capture.py` and
`B200Source` need the hardware. Recordings are large and git-ignored:
move `captures/*.sigmf-*` between machines by USB or a shared folder.

## Setup (Windows, Miniforge/radioconda prompt)

```
git clone <repo-url>
cd sdr
conda env create -f environment.yml
conda activate sdr
python -m scripts.check_setup
```

On the machine with the B200, run `uhd_images_downloader` once, plug the
B200 into a USB 3 port, and check that `uhd_find_devices` lists it.

## Running

From the repo root:

```
pytest -v
python -m scripts.capture --freq 433.92e6 --seconds 5 --out captures/test
python -m scripts.view captures/test
```
