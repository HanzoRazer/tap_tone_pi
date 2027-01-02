"""Coherence and frequency response must not depend on recording level.

Uses the known-answer harness in ``tests/_util/coherence_harness.py``: the true
coherence (0.96) and response (0.50) follow from how the signals are built, so
they are not borrowed from another implementation.
"""

import sys
from pathlib import Path

import numpy as np
import pytest

from analyzer.analysis.fft import compute_transfer_function
from tap_tone_pi.core import dsp as core_dsp
from tests._util import coherence_harness as harness

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from phase2 import dsp as phase2_dsp  # noqa: E402

LEVELS = (0.5, 0.1, 0.01, 0.001)


def _core(x, y, fs):
    r = core_dsp.compute_transfer_and_coherence(x, y, int(fs))
    return r.freq_hz, r.coherence, r.H_mag


def _phase2(x, y, fs):
    r = phase2_dsp.compute_transfer_and_coherence(x, y, int(fs))
    return r.freq_hz, r.coherence, r.H_mag


def _analyzer(x, y, fs):
    f, h_mag, coh, _ = compute_transfer_function(x, y, fs)
    return f, coh, h_mag


ESTIMATORS = {"core": _core, "phase2": _phase2, "analyzer": _analyzer}


@pytest.fixture(params=sorted(ESTIMATORS))
def estimator(request):
    return ESTIMATORS[request.param]


class TestHarness:
    def test_passes_correct_and_catches_buggy_estimator(self):
        assert harness._self_test() == 0


class TestLevelIndependence:
    @pytest.mark.parametrize("rms", LEVELS)
    def test_known_answer(self, estimator, rms):
        passed, rows = harness.run_acceptance(estimator, levels=(rms,))
        assert passed, rows

    def test_float32_recording(self, estimator):
        """Captured audio is float32, which scipy carries through to the PSD."""

        def as_float32(x, y, fs):
            return estimator(x.astype(np.float32), y.astype(np.float32), fs)

        passed, rows = harness.run_acceptance(as_float32, levels=LEVELS)
        assert passed, rows

    def test_silence_reads_zero(self, estimator):
        silence = np.zeros(48000, dtype=np.float32)
        _, coh, h_mag = estimator(silence, silence, 48000)
        assert np.all(coh == 0.0)
        assert np.all(h_mag == 0.0)
