# aiatresp

`aiatresp` is a pure Python replacement for SolarSoft's `aia_get_response()` routine.

It computes the SDO/AIA temperature response functions for all coronal channels without requiring IDL or SolarSoft while remaining numerically consistent with the official AIA calibration files.

## Workflow Translation

```text
IDL (SolarSoft)
-------------------------------------------------------------
aia_get_response, '2014-03-29', channels, logt, tr, /chianti

                     ↓

Python (aiatresp)
-------------------------------------------------------------
from aiatresp import aia_response

response = aia_response(obstime="2014-03-29")
channels = response.channels
logt = response.logt
tr = response.response  # Array shape: (6, 101) -> (channels, temperature)
```

## Features

- **Pure Python Replacement for `aia_get_response`**: Computes time-dependent AIA temperature responses without any IDL or SolarSoft installation.
- **Dynamic SSW Catalog Tracking**: Automatically fetches live SolarSoft calibration indices (`https://hesperia.gsfc.nasa.gov/ssw/sdo/aia/response/`) to auto-discover active calibration versions (V1–V10, preflight, and future releases like V11) without hardcoded lookup tables.
- **Time-Dependent Degradation & Crosstalk**: Full support for time-dependent EVE degradation corrections and channel crosstalk.
- **On-Demand Storage Discipline**: Downloads only the specific single calibration version files needed into cross-platform cache locations (`platformdirs`).
- **Parallel Downloader & Calculator**: Multi-part parallel chunk downloader for maximum speed and vectorized NumPy integration.
- **`scipy.io.readsav` Drop-in Compatibility**: Includes `read_aia_response` helper exposing `.channels`, `.logt`, `.tr`, and `.units`.

## Installation

### Via PyPI (Recommended)
```bash
pip install aiatresp
```

### Via Conda-Forge
```bash
conda install -c conda-forge aiatresp
```

### From Source
```bash
git clone https://github.com/Jagathesh04/aiatresp.git && cd aiatresp
pip install -e .
```


## Usage

### 1. By Observation Date
You can calculate temperature response functions by passing an ISO date string:
```python
from aiatresp import aia_response

response = aia_response(obstime="2017-01-01T00:00:00")
print("Channels:", response.channels)
print("Response shape:", response.response.shape)  # (6, 101) -> (channels, temperature)
```

### 2. By Auto-Parsing FITS Directories
Pass `obstime="auto"` and supply the directory containing AIA FITS files:
```python
from aiatresp import aia_response

response = aia_response(obstime="auto", fits_dir="/path/to/my/fits/directory")
```


### 3. Command-Line Interface (CLI)

```bash
# Output text and .npz response files from observation time
aia-response --observation-time "2019-01-01T00:00:00" --output resp.npz --text-output resp.dat

# Display environment & cache diagnostics
aia-response info

# Clear cached calibration files
aia-response --clear-cache
```

## Scientific Validation

Side-by-side comparison plots and numerical validation against SolarSoft IDL across 13 response-table calibration configurations (`preflight` through `v10c`) are documented in [COMPARISON.md](COMPARISON.md) (standard IDL `float32` vs. `aiatresp` `float64`), [COMPARISON_F64.md](COMPARISON_F64.md) (forced IDL `float64` vs. `aiatresp` `float64`), and [docs/VERSIONS.md](docs/VERSIONS.md).

The full mathematical derivation, four-term error-budget decomposition ($+3.39 \times 10^{-5}$ CODATA $hc$ scale difference vs. SSW `12398.0` plus sub-ppm `float32`/`float64` terms), and $1.0 \times 10^{-14}$ aligned machine-epsilon proof are detailed in [docs/MATHEMATICAL_VERIFICATION.md](docs/MATHEMATICAL_VERIFICATION.md).

![AIA Temperature Response Comparison (V10c, float64)](docs/version_plots/f64/compare_v10c_f64.png)

![Precision Convergence Cascade](docs/version_plots/error_cascade.png)

![Sub-ppm Spectral Residual Beyond CODATA hc](docs/version_plots/error_subppm_spectrum.png)

![Tier 4 Aligned float64 Residuals](docs/version_plots/error_machine_epsilon.png)

## Verification & Testing

Run the automated test suite with `pytest`:
```bash
pytest -v
```

Run the scientific verification and numerical equivalence scripts against SolarSoft reference standards:
```bash
python examples/compare_with_ssw.py
python examples/prove_numerical_equivalence.py
```

## Authors & Contributors

Made by [Jagatheshwaran R](https://github.com/Jagathesh04) and [Aparna G R](https://github.com/aparna-g-r).

[![Contributors](https://contrib.rocks/image?repo=Jagathesh04/aiatresp)](https://github.com/Jagathesh04/aiatresp/graphs/contributors)

## License

Distributed under the terms of the [MIT License](LICENSE).
