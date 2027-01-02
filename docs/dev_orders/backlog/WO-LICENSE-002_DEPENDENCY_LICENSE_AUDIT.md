# WO-LICENSE-002 — Dependency License Audit and NOTICE File

## Status

**QUEUED — NOT STARTED.** Raised 2027-01-01 by WO-LICENSE-001 (add MIT LICENSE),
which placed dependency licensing explicitly out of its scope.

## First item: PyQt6 is GPL-3.0-only

Resolve this before the rest of the audit. It is the one known finding that
bears on commercial distribution.

What was observed on 2027-01-01, at `origin/main` `52b8f3c`:

- `pyproject.toml` lists `PyQt6>=6.5,<7` as a **required** dependency, and
  `requirements-analyzer.txt` lists it too.
- A fresh install resolved PyQt6 6.12.2, whose package metadata declares
  `GPL-3.0-only`. Its publisher, Riverbank Computing, also sells a commercial
  license.
- 13 files under `analyzer/` import PyQt6, as do 8 test files. Nothing in the
  `tap_tone_pi/` package imports it.
- `analyzer/` is not in the `[tool.setuptools.packages.find]` include list, so
  built wheels do not contain the GUI, yet installing one still pulls in PyQt6.
- PySide6, named in WO-LICENSE-001, is not used anywhere in the Python source.

**Why it matters.** TTP's own source can be released under MIT. Distributing the
desktop GUI together with PyQt6 would generally bring GPL terms to the combined
work unless a commercial PyQt license is held. That is a working understanding,
not legal advice; confirm it with counsel before relying on it in the NSF
submission or a commercial release.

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
2. List the license of every runtime, `dev` and `server` dependency, including
   transitive ones, with the version inspected and where the license was read.
   Check the license files themselves: package metadata can be incomplete.
3. Include native libraries bundled in wheels, such as Qt, PortAudio and the
   numerical libraries shipped with NumPy and SciPy.
4. Add a `NOTICE` file if the results call for one.

## Out of scope

Carrying out a PySide6 port or changing dependencies, which need their own order
once the decision is made; SPDX headers; the audit of sample data, fixtures and
other third-party assets; the `guitar_tap` and `luthiers-toolbox` repositories.

## Acceptance

- The PyQt6 decision is recorded with its date and who made it.
- Every dependency in scope has a license, version and source recorded; anything
  undetermined is marked as such rather than guessed.
- `NOTICE` exists, or the record says why none is needed.
