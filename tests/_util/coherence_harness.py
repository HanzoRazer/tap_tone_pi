#!/usr/bin/env python3
"""
coherence_harness.py — a known-answer acceptance gate for coherence / frequency
response, for the tap_tone_pi fix.

WHY THIS EXISTS
The coherence/response bug reads correctly at normal signal level and wrong at
quiet level, because a fixed additive epsilon in a spectral denominator gets
swamped by the signal when it's loud and dominates when it's quiet. The existing
tests pass through the bug because they only run at one (normal) level. This
harness fails closed at quiet level, so a fix can't be called done until the
reading is level-INDEPENDENT.

HOW THE TRUTH IS KNOWN (analytic, not borrowed from another implementation)
Build two channels from independent white sources:
    x = s
    y = a*s + n          s, n independent, white, zero-mean
Then, frequency-flat and exact in expectation:
    frequency response  |H| = a
    coherence           gamma^2 = a^2 * var(s) / (a^2 * var(s) + var(n))
Scaling x and y by any gain leaves both ratios unchanged — that scale-invariance
is the whole test. A correct estimator returns the same numbers at every level;
an additive-epsilon estimator does not.

The harness does three things, in order:
  1. Verifies its own generator against scipy at normal level (proves the target).
  2. Proves it has teeth: a deliberately-buggy estimator must PASS loud, FAIL quiet.
  3. Only then judges the estimator you point it at, across an RMS sweep.

USE AGAINST YOUR CODE
    from coherence_harness import run_acceptance
    def my_adapter(x, y, fs):
        # call core/dsp.py (or scripts/phase2/dsp.py), return (coherence, response)
        # each may be a scalar or a per-frequency array.
        ...
        return coherence, response
    passed, _ = run_acceptance(my_adapter, levels=(0.1, 0.01))
    assert passed            # fails the fix until quiet-level reads right

Run the self-test:  python coherence_harness.py   (exit 0 = harness sound)
Dependencies: numpy, scipy.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from scipy.signal import welch, csd, coherence

# --- analytic truth -------------------------------------------------------
TRUE_RESPONSE = 0.50  # a
TRUE_COHERENCE = 0.96  # gamma^2
FS = 48000.0
NPERSEG = 4096
# long enough for ~250 averaging segments -> small estimator variance
SIG_LEN = 250 * (NPERSEG // 2) + NPERSEG


def make_known_answer_signals(
    n=SIG_LEN, fs=FS, response=TRUE_RESPONSE, coherence=TRUE_COHERENCE, rms=0.1, seed=0
):
    """Two channels with analytically known response and coherence at the
    requested input RMS. x is noise-free (so H1 is the right response estimator);
    all the incoherence lives in additive output noise on y."""
    a = response
    sigma_s = float(rms)  # rms(x) == std(s) for zero-mean white s
    # gamma^2 = a^2 s^2 / (a^2 s^2 + n^2)  ->  n^2 = a^2 s^2 (1-g)/g
    sigma_n = a * sigma_s * np.sqrt((1.0 - coherence) / coherence)
    rng = np.random.default_rng(seed)
    s = rng.normal(0.0, sigma_s, n)
    noise = rng.normal(0.0, sigma_n, n)
    x = s
    y = a * s + noise
    return x, y


def _band_mean(arr, f):
    """Mean over an interior band (5%-95% of Nyquist), avoiding DC/Nyquist edges.
    A scalar passes through unchanged."""
    arr = np.asarray(arr, dtype=np.float64)
    if arr.ndim == 0:
        return float(arr)
    lo, hi = 0.05 * f[-1], 0.95 * f[-1]
    m = (f >= lo) & (f <= hi)
    return float(np.mean(arr[m])) if m.any() else float(np.mean(arr))


# --- reference estimator (also the adapter example) -----------------------
def scipy_reference_estimator(x, y, fs, nperseg=NPERSEG):
    """Correct baseline: scipy coherence, and H1 = |Pxy|/Pxx for response."""
    kw = dict(fs=fs, nperseg=nperseg, detrend="constant")
    f, Cxy = coherence(x, y, **kw)
    _, Pxx = welch(x, scaling="density", **kw)
    _, Pxy = csd(x, y, scaling="density", **kw)
    resp = np.abs(Pxy) / Pxx
    return (f, Cxy, resp)


def _buggy_estimator(epsilon):
    """A deliberately-broken estimator: fixed additive epsilon in Pxx, which
    distorts BOTH response and coherence once the signal gets quiet. Used only
    to prove the harness catches the real bug's signature."""

    def est(x, y, fs, nperseg=NPERSEG):
        kw = dict(fs=fs, nperseg=nperseg, detrend="constant", scaling="density")
        f, Pxx = welch(x, **kw)
        _, Pyy = welch(y, **kw)
        _, Pxy = csd(x, y, **kw)
        Pxx_guarded = Pxx + epsilon
        resp = np.abs(Pxy) / Pxx_guarded
        coh = (np.abs(Pxy) ** 2) / (Pxx_guarded * Pyy)
        return (f, coh, resp)

    return est


def _measure(estimator, x, y, fs):
    """Normalize any estimator's return into (coherence, response) band means.
    Accepts (f, coh, resp) or (coh, resp); coh/resp scalar or array."""
    out = estimator(x, y, fs)
    if len(out) == 3:
        f, coh, resp = out
    elif len(out) == 2:
        coh, resp = out
        f = np.linspace(0.0, fs / 2.0, np.atleast_1d(coh).size)
    else:
        raise ValueError("estimator must return (f, coh, resp) or (coh, resp)")
    return _band_mean(coh, f), _band_mean(resp, f)


def run_acceptance(
    estimator,
    levels=(0.5, 0.1, 0.01, 0.001),
    coh_tol=0.03,
    resp_tol=0.03,
    label="estimator under test",
    verbose=True,
):
    """Judge `estimator` across an RMS sweep. Returns (passed, rows).
    passed is True only if coherence AND response are within tolerance of the
    analytic truth at EVERY level."""
    rows, passed = [], True
    for rms in levels:
        x, y = make_known_answer_signals(rms=rms, seed=0)
        mc, mr = _measure(estimator, x, y, FS)
        c_ok = abs(mc - TRUE_COHERENCE) <= coh_tol
        r_ok = abs(mr - TRUE_RESPONSE) <= resp_tol
        ok = c_ok and r_ok
        passed &= ok
        rows.append((rms, mc, mr, c_ok, r_ok))
    if verbose:
        print(
            f"  {label}  (truth: coherence={TRUE_COHERENCE}, response={TRUE_RESPONSE})"
        )
        print(f"    {'RMS':>8} | {'coherence':>11} | {'response':>10} | verdict")
        for rms, mc, mr, c_ok, r_ok in rows:
            v = (
                "PASS"
                if (c_ok and r_ok)
                else "FAIL("
                + ",".join([s for s, k in (("coh", c_ok), ("resp", r_ok)) if not k])
                + ")"
            )
            print(f"    {rms:8.3g} | {mc:11.3f} | {mr:10.3f} | {v}")
    return passed, rows


# --- self-test: prove the harness is sound and has teeth ------------------
def _self_test():
    print("=" * 70)
    print("harness self-test (runs before the harness is trusted to judge)")
    print("=" * 70)

    print(
        "\n[1] generator verified against scipy across the full sweep (0.5 -> 0.001):"
    )
    good, _ = run_acceptance(scipy_reference_estimator, label="scipy reference")
    if not good:
        print(
            "\nHARNESS BROKEN: a correct (scipy) estimator did not pass. "
            "The generator or tolerances are wrong; fix before judging code."
        )
        return 2

    print("\n[2] teeth — a bug a normal-level-only test MISSES:")
    print("    (eps in Pxx: reads fine at RMS 0.1, wrong by RMS 0.01 —")
    print("     the signature the phase-2 coherence bug had)")
    buggy, _ = run_acceptance(_buggy_estimator(epsilon=8e-9), label="buggy (large eps)")
    if buggy:
        print("\nHARNESS BROKEN: the buggy estimator passed. No teeth.")
        return 2

    print(
        "\n[3] deep-rung teeth — a loopback-SIZED bug the 0.001 rung exists to catch:"
    )
    print("    (a tiny eps reads fine all the way down to 0.01 and only fails at")
    print(
        "     0.001 — same signature as the loopback path: ~0.15 where truth is 0.50)"
    )
    lb = _buggy_estimator(epsilon=1e-10)
    slip, _ = run_acceptance(
        lb, levels=(0.5, 0.1, 0.01), label="loopback-sized, sweep floored at 0.01"
    )
    caught_fails, _ = run_acceptance(
        lb, levels=(0.5, 0.1, 0.01, 0.001), label="loopback-sized, 0.001 rung added"
    )
    if not slip:
        print(
            "\nHARNESS DEMO INVALID: the loopback-sized bug was already caught at "
            "0.01, so the 0.001 rung's unique value isn't shown (eps too large)."
        )
        return 2
    if caught_fails:
        print("\nHARNESS BROKEN: the 0.001 rung did NOT catch the loopback-sized bug.")
        return 2
    print(
        "    -> slips the 0.01-floor sweep (PASS), caught only when 0.001 is added (FAIL)."
    )
    print("       That is the rung earning its place.")

    print("\n" + "=" * 70)
    print(
        "RESULT: harness sound — passes a correct estimator at every level, catches a"
    )
    print(
        "normal-miss bug, and the 0.001 rung catches a loopback-sized one a 0.01 floor"
    )
    print(
        "would wave through. Point run_acceptance() at core/dsp.py, scripts/phase2/dsp.py"
    )
    print(
        "AND the loopback path (adapter_example.py); not done until all PASS every level."
    )
    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(_self_test())
