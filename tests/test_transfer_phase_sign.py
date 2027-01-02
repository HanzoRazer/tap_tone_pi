"""Transfer-function phase must follow H = roving / reference.

A roving signal that arrives late has negative phase: for a delay of ``d``
seconds the true phase at frequency ``f`` is ``-360 * f * d`` degrees.
"""

import sys
from pathlib import Path

import numpy as np
import pytest

from analyzer.analysis.fft import compute_transfer_function
from tap_tone_pi.core import dsp as core_dsp

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from phase2 import dsp as phase2_dsp  # noqa: E402

FS = 48000


def _core(ref, rov):
    r = core_dsp.compute_transfer_and_coherence(ref, rov, FS)
    return r.freq_hz, r.H_phase_deg


def _phase2(ref, rov):
    r = phase2_dsp.compute_transfer_and_coherence(ref, rov, FS)
    return r.freq_hz, r.H_phase_deg


def _analyzer(ref, rov):
    f, _, _, phase = compute_transfer_function(ref, rov, FS, nperseg=4096)
    return f, phase


@pytest.mark.parametrize("estimator", [_core, _phase2, _analyzer])
class TestPhaseSign:
    @pytest.mark.parametrize("delay_samples", [24, -24])
    def test_known_delay(self, estimator, delay_samples):
        source = np.random.default_rng(0).standard_normal(FS * 5)
        ref = source[100:-100]
        rov = source[100 - delay_samples : source.size - 100 - delay_samples]

        freqs, phase = estimator(ref, rov)

        band = (freqs >= 50) & (freqs <= 800)  # stays inside +/-180 degrees
        expected = -360.0 * freqs[band] * delay_samples / FS
        np.testing.assert_allclose(phase[band], expected, atol=3.0)
