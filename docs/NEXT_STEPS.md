# What to implement, in order

Each step has tests, so `pytest -v` shows your progress. Start on the
coding laptop: steps 1 to 3 need no radio.

## 1. `sdrlib/iq_file.py`: `save_iq`, `load_iq`, `num_samples`

The foundation. Everything else reads or writes files through these.
Done when: `pytest tests/test_iq_file.py -v` is all green.

Things to understand, not just make pass:
- why complex64 is 8 bytes per sample
- why `np.fromfile`'s `offset` is bytes but ours is samples

## 2. `sdrlib/sources.py`: `FileSource`

Done when: `pytest tests/test_sources.py -v` is green.
This is what lets your later decoders run on recordings on the coding laptop.

## 3. `sdrlib/dsp.py`: `power_db`, `power_spectrum`, `spectrogram`

Done when: `pytest tests/test_dsp.py -v` is green. The OOK test uses a
fake garage-remote style signal, so passing it means your spectrogram
can already "see" on/off bits.

## 4. `scripts/view.py`

No tests here; the test is looking at the plot. Make yourself a fake
recording first so you have something to view before touching the radio:

```python
# in a Python prompt, from the repo root
from tests.conftest import make_ook
from sdrlib import iq_file
x = make_ook([1,0,1,1,0,0,1,0]*20, 500e-6, 50e3, 1e6)
iq_file.save_iq("captures/fake_ook", x, 1e6, 433.92e6, "synthetic")
```

Then `python -m scripts.view captures/fake_ook`. You should see the bit
pattern in the top plot and a line 50 kHz above centre in the others.

## 5. `sdrlib/sources.py`: `B200Source` (radio laptop)

Try the `recv_num_samps` shortcut first to prove samples arrive, then
build the proper streamer version. Test it by hand:

```
python -c "from sdrlib.sources import B200Source; s=B200Source(100e6, 1e6); print(abs(s.read(10000)).max()); s.close()"
```

## 6. `scripts/capture.py`, then the first real recording

Find your remote's frequency first. Most garage remotes are 433.92 MHz
(EU/UK) or 300 to 390 MHz (US), and the FCC ID / label inside often says.
Run `uhd_fft -f 433.92e6 -s 2e6` and press the button: you want a
burst that appears only while pressed.

Then capture tuned ~200 kHz off it (avoids the DC spike), e.g.

```
python -m scripts.capture --freq 433.72e6 --rate 2e6 --gain 30 --seconds 5 --out captures/remote_A --note "button A x3"
```

Copy it to the coding laptop and view it. Once you can see the bursts,
the next stage is demodulating the on/off pattern into bits, which we
plan together after this.

## When you get stuck

Post your code or the error in the project thread and ask for a review.
