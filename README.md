# sdr

Experiments with an Ettus B200: first goal is reverse-engineering an RF
garage door remote, later raw frames from a 2.4 GHz sensor.

## Layout

```
sdrlib/            shared code, imported by scripts
  iq_file.py       save/load recordings (SigMF: .sigmf-data + .sigmf-meta)
  sources.py       B200Source / FileSource behind one read(n) interface
  dsp.py           power, spectrum, spectrogram
scripts/
  check_setup.py   environment + device check (complete)
  capture.py       B200 -> recording            (radio laptop)
  view.py          plot a recording             (either laptop)
tests/             pytest: tells you when each piece works
captures/          recordings live here, git-ignored
docs/NEXT_STEPS.md what to implement, in order
```

Files marked "done for you" are plumbing. Anything raising
`NotImplementedError` is yours, with a TODO list in its docstring.

## Two laptops

| | Radio laptop | Coding laptop |
|---|---|---|
| B200 attached | yes | no |
| `capture.py` | yes | no |
| `view.py`, tests, analysis | yes | yes |

Code syncs with git. Recordings are big and git-ignored: copy
`captures/*.sigmf-*` across by USB or a cloud folder.

## Setup (both laptops, Windows, from the Miniforge/radioconda prompt)

```
git clone https://github.com/higgyone/sdr
cd sdr
conda env create -f environment.yml
conda activate sdr
python -m scripts.check_setup
```

Radio laptop only, once: `uhd_images_downloader`, then plug in the B200
(USB 3 port) and `uhd_find_devices` should list it.

## Running things

Always from the repo root, with `python -m`:

```
pytest -v                                   # progress meter
python -m scripts.capture --freq 433.92e6 --seconds 5 --out captures/test
python -m scripts.view captures/test
```
