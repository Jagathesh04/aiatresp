# Changelog

All notable changes to `aiatresp` will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.3] - 2026-12-17

### Fixed
- **`aiapy >= 0.12` Calibration Version Forwarding (`generator.py`, `prove_numerical_equivalence.py`):** Explicitly pass the loaded correction table's `VER_NUM` as `calibration_version` to `Channel.wavelength_response()` (and `degradation()` / `_select_epoch_from_correction_table()` in verification scripts) when supported by `aiapy`, preventing `aiapy 0.12+` from defaulting to `LATEST_CORRECTION_VERSION = 10` on historical `V1`–`V9` response tables.
- **Calibration `ValueError` Fast-Fail (`generator.py`):** Avoid resetting Astropy's download cache on non-cache calibration `ValueError` exceptions.

## [0.1.2] - 2026-12-16

### Fixed
- **`aiapy >= 0.11` Compatibility (`generator.py`, `prove_numerical_equivalence.py`):** Support `aiapy.calibrate.utils` with fallback to `aiapy.calibrate.util` for `get_correction_table`.
- **Version-Matched Response Tables (`catalog.py`, `models.py`, `generator.py`):** Added `resolve_response_table_filename`, `ResponseRequest.response_version`, and explicit loading via `aiapy.calibrate.utils.get_correction_table` (with `util` fallback) so every calibration release and sub-version (`preflight`, `v2`–`v4`, `v6a`/`v6b`, `v7`, `v8a`/`v8b`, `v9`, `v10a`/`v10b`/`v10c`) evaluates with its matching degradation table instead of defaulting to `V10c`.
- **Pre-flight GENX Mapping:** Fixed `resolve_genx_filenames(1)` to map to `aia_preflight_*` rather than `aia_V2_*`.
- **Native Grid Preservation:** Bypassed redundant temperature interpolation when requested `logt` matches `TOTAL.LOGTE` within `1e-6` dex, preventing `float32` grid casting rounding near steep channel slopes.
- **Mirror URL Rewriting:** Corrected SolarSoft mirror translation between `/ssw/` and `/solarsoft/` paths and prioritized active SOHO mirrors in catalog discovery.

### Added
- **Mathematical Equivalence & Error Verification:** Added `examples/prove_numerical_equivalence.py` and `docs/MATHEMATICAL_VERIFICATION.md` documenting exact error-budget decomposition (`+3.39e-5` CODATA `hc` scale offset vs. `12398.0`, sub-ppm `float32`/`float64` terms) and `~1e-14` machine-epsilon parity across epochs.
- **Multi-Version Comparison Suite:** Added shared benchmark utilities (`examples/_benchmark_common.py`), 13-version standard (`COMPARISON.md`) and forced `float64` (`COMPARISON_F64.md`) comparison reports, and embedded verification figures (`docs/version_plots/`).
- **Regression Tests:** Expanded `tests/test_compat.py` and `tests/test_response_calculation.py` to cover all 13 calibration sub-versions, `preflight` resolution, local correction tables, and native grid preservation.

## [0.1.1] - 2026-07-24

### Added
- **Comprehensive 13-Release Verification Matrix**: Added full side-by-side comparison plots, error matrices, and numerical validation across all 13 official SDO/AIA calibration releases (preflight, V2 to V10c) in `COMPARISON.md` and `docs/version_plots/`.
- **Author Attribution**: Added co-author Aparna G R to `pyproject.toml`, `README.md`, and package metadata.
- **Visual README Badges**: Added GitHub circular profile avatar bubbles and dynamic contributor metrics.

### Changed
- **Network Resilience & Offline Fallback**: Implemented automatic cache persistence when using offline defaults, multi-mirror retry loops, and graceful network outage handling in `downloader.py` and `catalog.py`.
- **Modern Conda-Forge Recipe**: Updated Conda-Forge recipe to Rattler `v1` schema (`schema_version: 1`).

## [0.1.0] - 2026-07-22

### Added
- **Pure Python Core:** Complete native replacement for SolarSoft's `aia_get_response` routine without IDL runtime dependencies.
- **Support for Calibration Versions:** Supports all AIA calibration versions (Version 1 / Pre-flight through Version 10).
- **Time-Dependent Degradation:** Time-dependent instrument degradation corrections and EVE normalization.
- **Platform Cache Management:** Cross-platform cache directory using `platformdirs`.
- **Diagnostic CLI:** Added `aia-response --info` subcommand to display cache status, version information, and downloaded data files.
- **16-Part Parallel Downloader:** Multi-threaded chunk downloader with exponential backoff and jitter for reliable data retrieval.
- **Scientific Verification Suite:** Added `examples/compare_with_ssw.py` computing Max Relative Error and RMSE against SolarSoft IDL baseline outputs.
- **Consolidated Test Suite:** `tests/test_all.py` pytest suite with zero hardcoded username paths.
- **GitHub Actions CI:** `.github/workflows/ci.yml` matrix testing across Python 3.10, 3.11, and 3.12.
