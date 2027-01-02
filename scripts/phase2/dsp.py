# INSTRUMENT CLASS: MEASUREMENT
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Literal

import numpy as np
import scipy
from scipy.signal import csd, welch

# Provenance constants for reproducibility audit trail
# 1.1.0: coherence and |H| no longer depend on recording level
# 1.2.0: phase sign corrected to roving/reference (1.1.0 and earlier are negated)
DSP_ALGO_VERSION = "1.2.0"
DSP_ALGO_ID = "phase2_transfer_coherence"

WindowName = Literal["hann", "hamming", "blackman", "boxcar"]


def get_dsp_provenance() -> Dict[str, str]:
    """Return provenance metadata for DSP computations."""
    return {
        "algo_id": DSP_ALGO_ID,
        "algo_version": DSP_ALGO_VERSION,
        "numpy_version": np.__version__,
        "scipy_version": scipy.__version__,
    }


@dataclass(frozen=True)
class TFResult:
    freq_hz: np.ndarray
    H: np.ndarray  # complex transfer function roving/reference
    H_mag: np.ndarray  # |H|
    H_phase_deg: np.ndarray  # angle(H) in degrees
    coherence: np.ndarray  # gamma^2
    pxx: np.ndarray  # ref PSD
    pyy: np.ndarray  # rov PSD


def _ratio_or_zero(numerator: np.ndarray, denominator: np.ndarray) -> np.ndarray:
    """Divide, returning 0 where the denominator is exactly zero (silence).

    Nothing is added to the denominator. Spectral densities scale with the
    square of signal level, so any added constant biases quiet recordings:
    the reading would depend on how loud the tap was.

    A 0 returned this way means "no signal to judge", not a measured zero.
    """
    return np.divide(
        numerator,
        denominator,
        out=np.zeros_like(numerator),
        where=denominator > 0,
    )


def compute_transfer_and_coherence(
    x_ref: np.ndarray,
    x_rov: np.ndarray,
    fs: int,
    *,
    nperseg: int = 4096,
    noverlap: int | None = None,
    window: WindowName = "hann",
    fmin_hz: float = 30.0,
    fmax_hz: float = 2000.0,
) -> TFResult:
    x_ref = np.asarray(x_ref, dtype=np.float32).reshape(-1)
    x_rov = np.asarray(x_rov, dtype=np.float32).reshape(-1)
    n = min(x_ref.size, x_rov.size)
    x_ref = x_ref[:n]
    x_rov = x_rov[:n]

    if noverlap is None:
        noverlap = nperseg // 2

    # Cross-spectrum and autospectra
    # csd(a, b) is conj(A) * B, so reference goes first for H = roving/reference
    f, Pxy = csd(
        x_ref,
        x_rov,
        fs=fs,
        window=window,
        nperseg=nperseg,
        noverlap=noverlap,
        scaling="density",
    )
    _, Pxx = welch(
        x_ref,
        fs=fs,
        window=window,
        nperseg=nperseg,
        noverlap=noverlap,
        scaling="density",
    )
    _, Pyy = welch(
        x_rov,
        fs=fs,
        window=window,
        nperseg=nperseg,
        noverlap=noverlap,
        scaling="density",
    )

    # float64 so the product of two small densities cannot underflow
    Pxx = Pxx.astype(np.float64)
    Pyy = Pyy.astype(np.float64)
    Pxy = Pxy.astype(np.complex128)

    # Transfer function (roving/reference)
    H = _ratio_or_zero(Pxy, Pxx)

    # Coherence gamma^2 = |Pxy|^2 / (Pxx * Pyy)
    coh = _ratio_or_zero(np.abs(Pxy) ** 2, Pxx * Pyy)
    coh = np.clip(coh, 0.0, 1.0)

    # Band limit
    mask = (f >= fmin_hz) & (f <= fmax_hz)
    f2 = f[mask].astype(np.float32)
    H2 = H[mask].astype(np.complex64)
    coh2 = coh[mask].astype(np.float32)
    Pxx2 = Pxx[mask].astype(np.float32)
    Pyy2 = Pyy[mask].astype(np.float32)

    mag = np.abs(H2).astype(np.float32)
    ph = (np.angle(H2) * (180.0 / np.pi)).astype(np.float32)

    return TFResult(
        freq_hz=f2,
        H=H2,
        H_mag=mag,
        H_phase_deg=ph,
        coherence=coh2,
        pxx=Pxx2,
        pyy=Pyy2,
    )


def nearest_bin(freqs: np.ndarray, target_hz: float) -> int:
    freqs = np.asarray(freqs, dtype=np.float32)
    return int(np.argmin(np.abs(freqs - float(target_hz))))
