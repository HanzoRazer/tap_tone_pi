# WO-LICENSE-002 — Dependency License Audit and NOTICE File

## Status

**QUEUED — NOT STARTED.** Raised 2027-01-01 by WO-LICENSE-001 (add MIT LICENSE),
which placed dependency licensing explicitly out of its scope. Scope expanded and
initial evidence gathered by WO-LICENSE-003; see
[the execution log](../../../evidence/pr54/WO-LICENSE-003_execution_log.md).

Findings are tagged `PROPOSED`, `CONFIRMED`, `INCONCLUSIVE` or `NEEDS_COUNSEL`.

## First item: PyQt6 is GPL-3.0-only

Resolve this before the rest of the audit. It is the one known finding that
bears on commercial distribution.

What was observed on 2027-01-01, at `origin/main` `52b8f3c`:

- `pyproject.toml` lists `PyQt6>=6.5,<7` as a **required** dependency, and
  `requirements-analyzer.txt` lists it too.
- A fresh install resolved PyQt6 6.12.2, whose package metadata declares
  `GPL-3.0-only`. The license file it ships is GPL version 3. **CONFIRMED**:
  [PyQt6 summary](../../../evidence/pr54/licenses/PyQt6.summary.md).
- Its publisher, Riverbank Computing, also sells a commercial license.
  **PROPOSED**: needs a dated publisher source.
- 13 files under `analyzer/` import PyQt6, as do 8 test files. Nothing in the
  `tap_tone_pi/` package imports it.
- `analyzer/` is not in the `[tool.setuptools.packages.find]` include list, so
  built wheels do not contain the PyQt6 GUI, yet installing one still pulls in
  PyQt6. **CONFIRMED** by building, listing and installing the wheel:
  [GUI entries](../../../evidence/pr54/gui_in_wheel.txt) (empty),
  [PyQt6 packages installed](../../../evidence/pr54/pyqt6_in_wheel_deps.txt).
  The separate Tkinter GUI in `tap_tone_pi/gui/` is in the wheel.
- `build_analyzer.py` packages the PyQt6 GUI as a standalone application with
  PyInstaller. No GitHub release had an uploaded binary on 2027-01-01; whether
  one was shared by other means is not known.
- PySide6, named in WO-LICENSE-001, is not used anywhere in the Python source.

**Why it matters.** TTP's own source can be released under MIT. Distributing the
desktop GUI together with PyQt6 would generally bring GPL terms to the combined
work unless a commercial PyQt license is held. **NEEDS_COUNSEL**: this is a
working understanding, not legal advice. Confirm it before relying on it in the
NSF submission or a commercial release.

**Decision needed from Ross:**

| Option | Consequence |
| --- | --- |
| Buy a commercial PyQt license | No port; recurring or per-developer cost to be quoted |
| Port the GUI to PySide6 (LGPL) | Code change across the 13 `analyzer/` files and 8 tests; LGPL obligations still apply |
| Keep PyQt6 and distribute the GUI under GPL terms | No port or fee; constrains a closed commercial GUI |

Moving PyQt6 to an optional extra could separately keep it out of headless
installs. It does not settle the GUI's licensing.

## Scope

1. Record the PyQt6 decision.
2. List the license of every runtime, `dev` and `server` dependency, with the
   version inspected and where the license was read. Check the license files
   themselves: package metadata can be incomplete. The seven primary runtime
   dependencies have a first pass in
   [`evidence/pr54/licenses/`](../../../evidence/pr54/licenses/).
3. **Build-system dependencies:** `setuptools`, from `[build-system] requires`,
   and PyInstaller, from `requirements-analyzer.txt`. There is no `setup.py`.
4. **OS/system packages:** every prerequisite install in the README, docs, CI and
   setup scripts. Known so far: `portaudio19-dev` and `python3-dev`
   (`README.md`); `python3-pip`, `python3-venv`, `portaudio19-dev` and
   `libsndfile1` (`docs/QUICKSTART_PI.md`); and the list built in
   `.cursor/install.sh`. There is no Dockerfile.
5. **Native libraries bundled by dependencies:** the Qt runtime, which arrives in
   the separate `PyQt6-Qt6` wheel; PortAudio, including ASIO variants, in
   `sounddevice`; OpenBLAS and compiler runtimes in NumPy and SciPy; FreeType and
   others in matplotlib; and any other native payload in an installed wheel.
   Payloads differ by platform, so inspect Raspberry Pi wheels as well as Windows.
6. **Transitive dependencies:** audit each one the same way as a primary one.
   Use `pip freeze` output such as
   [`wheel_freeze.txt`](../../../evidence/pr54/wheel_freeze.txt). Do not use
   `poetry.lock`: it lists five packages and omits PyQt6.
7. Add a `NOTICE` file if the results call for one.

## Out of scope

Carrying out a PySide6 port or changing dependencies, which need their own order
once the decision is made; SPDX headers; the audit of sample data, fixtures and
other third-party assets; the `guitar_tap` and `luthiers-toolbox` repositories.

## Acceptance

- The PyQt6 decision is recorded with its date and who made it.
- Every dependency in scope has a license, version and source recorded; anything
  undetermined is marked as such rather than guessed.
- `NOTICE` exists, or the record says why none is needed.
