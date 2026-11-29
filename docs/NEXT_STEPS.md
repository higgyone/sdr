# What to implement, in order

Steps 1 to 4 need no radio. Steps 1 to 3 have tests; `pytest -v` shows
progress.

## 1. `sdrlib/iq_file.py`: `save_iq`, `load_iq`, `num_samples`

Everything else reads or writes files through these.
Done when: `pytest tests/test_iq_file.py -v` is all green.

Worth understanding:
- why complex64 is 8 bytes per sample
- why `np.fromfile`'s `offset` is bytes but ours is samples

## 2. `sdrlib/sources.py`: `FileSource`

Done when: `pytest tests/test_sources.py -v` is green.
This lets later decoders run on recordings without the radio.

## 3. `sdrlib/dsp.py`: `power_db`, `power_spectrum`, `spectrogram`

Done when: `pytest tests/test_dsp.py -v` is green. The OOK test uses a
synthetic on/off-keyed signal, so passing it means the spectrogram
resolves individual bits.

## 4. `scripts/view.py`

No tests; check the plot by eye. Generate a synthetic recording to view
before using the radio:

```python
# in a Python prompt, from the repo root
from tests.conftest import make_ook
from sdrlib import iq_file
x = make_ook([1,0,1,1,0,0,1,0]*20, 500e-6, 50e3, 1e6)
iq_file.save_iq("captures/fake_ook", x, 1e6, 433.92e6, "synthetic")
```

Then `python -m scripts.view captures/fake_ook`. Expect the bit pattern
in the top plot and a line 50 kHz above centre in the others.

## 5. `sdrlib/sources.py`: `B200Source` (needs the B200)

Start with the `recv_num_samps` shortcut to confirm samples arrive, then
build the streamer version. Quick check:

```
python -c "from sdrlib.sources import B200Source; s=B200Source(100e6, 1e6); print(abs(s.read(10000)).max()); s.close()"
```

## 6. `scripts/capture.py`, then a first real recording

Find the transmitter's frequency with `uhd_fft -f 433.92e6 -s 2e6`
(many low-power devices use 433.92 MHz in Europe, 300 to 390 MHz in the
US; the FCC ID usually says). Look for a burst that appears only while
transmitting.

Capture tuned ~200 kHz off the signal to keep it clear of the DC spike:

```
python -m scripts.capture --freq 433.72e6 --rate 2e6 --gain 30 --seconds 5 --out captures/first --note "description"
```

Then open it with `scripts/view.py`. Once bursts are visible, the next
stage is demodulating them into bits.
