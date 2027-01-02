# WO-LICENSE-003 — Execution Log

**Status: IN_PROGRESS.** Evidence gathered 2027-01-01 on Windows, Python 3.14.0,
from commit `96b4fff`. No licensing opinion is given here.

| Task | State |
| --- | --- |
| 1. Wheel build and inspection | Done |
| 2. License verification, seven primary dependencies | Done |
| 3. Expand WO-LICENSE-002 scope | Done |
| 4. Translate review tags | Partly done: pass 2's three residual items are mapped below. Mapping each Medium finding needs the full review texts |
| 5. Record the reviews and residual risk | Partly done: pass 2's residual risk statement is in the PR body. The full text of pass 1 and pass 2 has not been supplied |
| 6. Merge hold | Done: `do-not-merge` label and notice in the PR body. `main` has no branch protection, so nothing technically prevents a merge |
| Detector seed in `trustworthy-ai-catalog` | Blocked: catalog not located. Entry drafted below |

## Results

- **CONFIRMED:** the wheel has no `analyzer/` files, and no Python file in it
  imports PyQt6 or PySide6. It does contain the Tkinter GUI, `tap_tone_pi/gui/`.
- **CONFIRMED:** installing the wheel installs PyQt6, PyQt6-Qt6 and PyQt6_sip.
- Wheel SHA-256:
  `a163bb089aa49dee5e59510c847c74f9298e1cf4fa1dc8c573ca74ae53d4448e`

| Package | Disposition |
| --- | --- |
| PyQt6 6.12.2 | CONFIRMED |
| sounddevice 0.5.6 | CONFIRMED (Python package only) |
| jsonschema 4.26.0 | CONFIRMED |
| numpy 2.6.0 | NEEDS_COUNSEL |
| scipy 1.18.1 | NEEDS_COUNSEL |
| matplotlib 3.11.2 | NEEDS_COUNSEL |
| pyserial 3.5 | NEEDS_COUNSEL |

`NEEDS_COUNSEL` here means the declared metadata and the distributed file differ,
or no file was found. It does not assert a licensing problem.

## Departures from the order's commands

- The GUI path is `analyzer/`. `pyproject.toml` does not name it; the path comes
  from the repository layout. Matching is on the directory, because
  `tap_tone_pi/rub_buzz/analyzer.py` and
  `tap_tone_pi/agentic/contracts/analyzer_attention.py` are unrelated.
- The order looks for `LICENSE` at the top of `.dist-info`. Newer packages keep it
  in `.dist-info/licenses/`, so that command would have wrongly reported it
  missing for PyQt6, numpy, sounddevice and jsonschema. Both places were checked.
- The wheel environment was also used for the license check.
- The local build path in `wheel_freeze.txt` is replaced with `<local-path>`.
- Two whitespace hooks in `.pre-commit-config.yaml` skip the saved license files,
  which must keep their exact bytes to match their recorded hashes.

## Detector seed (instance 1 of 3, detector not built)

- **Class:** a claim about what a built artifact contains, made by reading the
  configuration meant to produce it.
- **Required evidence:** build the artifact and inspect it.
- **Instance 1:** PR #54 said wheels omit the GUI, based on `pyproject.toml`.
  Building confirmed this for the PyQt6 GUI and showed that a Tkinter GUI ships.
- **Build the detector when:** two more, unlike instances have been recorded.

## Pass 2 residual risk

Two review passes are reported for 2027-01-01. Pass 2's statement, as supplied:

> Lines 17–30 should not be treated as a completed legal determination. Lines 20–23 should be revalidated against final packaging artifacts, and the audit scope may need to include build/system dependencies explicitly.

The line numbers are read as referring to the WO-LICENSE-002 order at `96b4fff`,
where lines 20–23 are the import and wheel claims.

| Item | Was | Now | Basis |
| --- | --- | --- | --- |
| Lines 20–23 against packaging artifacts | PROPOSED | CONFIRMED for the wheel | Task 1. The PyInstaller application from `build_analyzer.py` was not built or inspected |
| Build/system dependencies in audit scope | PROPOSED | CONFIRMED | Task 3: scope items 3–6 of WO-LICENSE-002. The scope is expanded; that audit has not been done |
| Lines 17–30 as a legal determination | NEEDS_COUNSEL | NEEDS_COUNSEL | Needs a licensing opinion. The factual statements within the range carry their own tags |

## Acceptance checks (run at `0272c35`, in the order's sequence)

| # | Check | Result |
| --- | --- | --- |
| 1 | `wheel_contents.txt` exists and is not empty | PASS |
| 2 | `gui_in_wheel.txt` exists | PASS |
| 3 | `gui_in_wheel.txt` has zero lines | PASS |
| 4 | `wheel_deps.txt` exists | PASS |
| 5 | `wheel_freeze.txt` exists | PASS |
| 6 | `pyqt6_in_wheel_deps.txt` exists | PASS |
| 7 | `PyQt6.summary.md` exists | PASS |
| 8 | `review-2027-01-01.md` exists | **FAIL**: review text not supplied |
| 9 | PR body has the Residual Risk heading | **FAIL**: same cause |
| 10 | No Low / Medium / High labels in the PR body | PASS |
| 11 | PR body has the HOLD notice | PASS |
| 12 | WO-LICENSE-002 scope names the added categories | PASS |

**Update after pass 2:** check 9 now passes. Check 8 now expects two files,
`review-2027-01-01-pass1.md` and `review-2027-01-01-pass2.md`; both are still
missing, so it remains a **FAIL**. CI passed at `4f99d1d` (14 of 14 checks).
