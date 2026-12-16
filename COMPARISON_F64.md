# Double-Precision (float64) Verification: SolarSoft IDL vs. `aiatresp` (Python)

This document reports double-precision (**float64**) numerical verification between SolarSoft IDL (forced `float64` temperature-response integration) and `aiatresp` across **13 response-table calibration configurations**.

Mathematical derivation and precision decomposition ($+3.39 \times 10^{-5}$ CODATA $hc$ offset vs. $1.0 \times 10^{-14}$ aligned machine-epsilon parity) are documented in [MATHEMATICAL_VERIFICATION.md](docs/MATHEMATICAL_VERIFICATION.md).

---

## Calibration Release Verification Matrix

| Case | Calibration Version | Release Timestamp | Max Abs Diff | RMSE | Max Rel Diff | Peak Rel Diff (>1% Peak) |
|---|---|---|---|---|---|---|
| `preflight` | Pre-flight | `2010-05-01T00:00:00` | `4.773e-29` | `4.658e-30` | `3.494e-05` | `3.492e-05` |
| `v2` | Version 2 (Nov 2011) | `2011-11-29T00:00:00` | `3.993e-29` | `4.092e-30` | `3.494e-05` | `3.492e-05` |
| `v3` | Version 3 (Sep 2012) | `2012-09-26T20:12:21` | `3.900e-29` | `4.010e-30` | `3.494e-05` | `3.491e-05` |
| `v4` | Version 4 (Jan 2013) | `2013-01-09T20:48:35` | `3.520e-29` | `3.574e-30` | `3.493e-05` | `3.492e-05` |
| `v6a` | Version 6a (May 2014) | `2014-05-09T02:58:12` | `4.493e-29` | `4.296e-30` | `3.493e-05` | `3.492e-05` |
| `v6b` | Version 6b (Oct 2014) | `2014-10-27T23:00:30` | `4.470e-29` | `4.278e-30` | `3.493e-05` | `3.492e-05` |
| `v7` | Version 7 (Nov 2017) | `2017-11-29T19:56:26` | `4.470e-29` | `4.278e-30` | `3.493e-05` | `3.492e-05` |
| `v8a` | Version 8a (Nov 2017) | `2017-11-30T05:11:27` | `4.096e-29` | `3.914e-30` | `3.493e-05` | `3.492e-05` |
| `v8b` | Version 8b (Dec 2017) | `2017-12-10T05:06:27` | `3.995e-29` | `3.818e-30` | `3.493e-05` | `3.492e-05` |
| `v9` | Version 9 (Jul 2020) | `2020-07-06T21:54:52` | `3.232e-29` | `3.032e-30` | `3.493e-05` | `3.492e-05` |
| `v10a` | Version 10a (Oct 2020 18:00) | `2020-10-28T18:00:00` | `3.008e-29` | `2.933e-30` | `3.493e-05` | `3.492e-05` |
| `v10b` | Version 10b (Oct 2020 19:00) | `2020-10-28T19:00:00` | `3.025e-29` | `2.837e-30` | `3.493e-05` | `3.492e-05` |
| `v10c` | Version 10c (Nov 2020) | `2020-11-19T19:00:00` | `3.025e-29` | `2.837e-30` | `3.493e-05` | `3.492e-05` |

### Error-Budget Decomposition & Machine-Epsilon Parity

![Precision Convergence Cascade](docs/version_plots/error_cascade.png)

![Sub-ppm Spectral Residual Beyond CODATA hc](docs/version_plots/error_subppm_spectrum.png)

![Tier 4 Aligned float64 Residuals](docs/version_plots/error_machine_epsilon.png)

---

## 1. Pre-flight (float64)
- **Timestamp:** `2010-05-01T00:00:00`
- **Response Table:** `aia_preflight_20100501_000000_response_table.txt`
- **Max Absolute Difference:** `4.773e-29`
- **RMSE:** `4.658e-30`
- **Max Relative Difference:** `3.494e-05`
- **Peak-Region Relative Difference:** `3.492e-05`

![Pre-flight](docs/version_plots/f64/compare_preflight_f64.png)

---

## 2. Version 2 (Nov 2011) (float64)
- **Timestamp:** `2011-11-29T00:00:00`
- **Response Table:** `aia_V2_20111129_000000_response_table.txt`
- **Max Absolute Difference:** `3.993e-29`
- **RMSE:** `4.092e-30`
- **Max Relative Difference:** `3.494e-05`
- **Peak-Region Relative Difference:** `3.492e-05`

![Version 2 (Nov 2011)](docs/version_plots/f64/compare_v2_f64.png)

---

## 3. Version 3 (Sep 2012) (float64)
- **Timestamp:** `2012-09-26T20:12:21`
- **Response Table:** `aia_V3_20120926_201221_response_table.txt`
- **Max Absolute Difference:** `3.900e-29`
- **RMSE:** `4.010e-30`
- **Max Relative Difference:** `3.494e-05`
- **Peak-Region Relative Difference:** `3.491e-05`

![Version 3 (Sep 2012)](docs/version_plots/f64/compare_v3_f64.png)

---

## 4. Version 4 (Jan 2013) (float64)
- **Timestamp:** `2013-01-09T20:48:35`
- **Response Table:** `aia_V4_20130109_204835_response_table.txt`
- **Max Absolute Difference:** `3.520e-29`
- **RMSE:** `3.574e-30`
- **Max Relative Difference:** `3.493e-05`
- **Peak-Region Relative Difference:** `3.492e-05`

![Version 4 (Jan 2013)](docs/version_plots/f64/compare_v4_f64.png)

---

## 5. Version 6a (May 2014) (float64)
- **Timestamp:** `2014-05-09T02:58:12`
- **Response Table:** `aia_V6_20140509_025812_response_table.txt`
- **Max Absolute Difference:** `4.493e-29`
- **RMSE:** `4.296e-30`
- **Max Relative Difference:** `3.493e-05`
- **Peak-Region Relative Difference:** `3.492e-05`

![Version 6a (May 2014)](docs/version_plots/f64/compare_v6a_f64.png)

---

## 6. Version 6b (Oct 2014) (float64)
- **Timestamp:** `2014-10-27T23:00:30`
- **Response Table:** `aia_V6_20141027_230030_response_table.txt`
- **Max Absolute Difference:** `4.470e-29`
- **RMSE:** `4.278e-30`
- **Max Relative Difference:** `3.493e-05`
- **Peak-Region Relative Difference:** `3.492e-05`

![Version 6b (Oct 2014)](docs/version_plots/f64/compare_v6b_f64.png)

---

## 7. Version 7 (Nov 2017) (float64)
- **Timestamp:** `2017-11-29T19:56:26`
- **Response Table:** `aia_V7_20171129_195626_response_table.txt`
- **Max Absolute Difference:** `4.470e-29`
- **RMSE:** `4.278e-30`
- **Max Relative Difference:** `3.493e-05`
- **Peak-Region Relative Difference:** `3.492e-05`

![Version 7 (Nov 2017)](docs/version_plots/f64/compare_v7_f64.png)

---

## 8. Version 8a (Nov 2017) (float64)
- **Timestamp:** `2017-11-30T05:11:27`
- **Response Table:** `aia_V8_20171130_051127_response_table.txt`
- **Max Absolute Difference:** `4.096e-29`
- **RMSE:** `3.914e-30`
- **Max Relative Difference:** `3.493e-05`
- **Peak-Region Relative Difference:** `3.492e-05`

![Version 8a (Nov 2017)](docs/version_plots/f64/compare_v8a_f64.png)

---

## 9. Version 8b (Dec 2017) (float64)
- **Timestamp:** `2017-12-10T05:06:27`
- **Response Table:** `aia_V8_20171210_050627_response_table.txt`
- **Max Absolute Difference:** `3.995e-29`
- **RMSE:** `3.818e-30`
- **Max Relative Difference:** `3.493e-05`
- **Peak-Region Relative Difference:** `3.492e-05`

![Version 8b (Dec 2017)](docs/version_plots/f64/compare_v8b_f64.png)

---

## 10. Version 9 (Jul 2020) (float64)
- **Timestamp:** `2020-07-06T21:54:52`
- **Response Table:** `aia_V9_20200706_215452_response_table.txt`
- **Max Absolute Difference:** `3.232e-29`
- **RMSE:** `3.032e-30`
- **Max Relative Difference:** `3.493e-05`
- **Peak-Region Relative Difference:** `3.492e-05`

![Version 9 (Jul 2020)](docs/version_plots/f64/compare_v9_f64.png)

---

## 11. Version 10a (Oct 2020 18:00) (float64)
- **Timestamp:** `2020-10-28T18:00:00`
- **Response Table:** `aia_V10_20201028_180000_response_table.txt`
- **Max Absolute Difference:** `3.008e-29`
- **RMSE:** `2.933e-30`
- **Max Relative Difference:** `3.493e-05`
- **Peak-Region Relative Difference:** `3.492e-05`

![Version 10a (Oct 2020 18:00)](docs/version_plots/f64/compare_v10a_f64.png)

---

## 12. Version 10b (Oct 2020 19:00) (float64)
- **Timestamp:** `2020-10-28T19:00:00`
- **Response Table:** `aia_V10_20201028_190000_response_table.txt`
- **Max Absolute Difference:** `3.025e-29`
- **RMSE:** `2.837e-30`
- **Max Relative Difference:** `3.493e-05`
- **Peak-Region Relative Difference:** `3.492e-05`

![Version 10b (Oct 2020 19:00)](docs/version_plots/f64/compare_v10b_f64.png)

---

## 13. Version 10c (Nov 2020) (float64)
- **Timestamp:** `2020-11-19T19:00:00`
- **Response Table:** `aia_V10_20201119_190000_response_table.txt`
- **Max Absolute Difference:** `3.025e-29`
- **RMSE:** `2.837e-30`
- **Max Relative Difference:** `3.493e-05`
- **Peak-Region Relative Difference:** `3.492e-05`

![Version 10c (Nov 2020)](docs/version_plots/f64/compare_v10c_f64.png)

---

## Physical Constants Note
- **CODATA $hc$ Scale Offset ($+3.39 \times 10^{-5}$):** `aiatresp` and `aiapy` compute photon energy using CODATA $hc = 12398.4198433\ \text{eV}\cdot\text{\AA}$, whereas IDL `aia_bp_parse_effarea.pro` hardcodes `12398.0` $\text{eV}\cdot\text{\AA}$ (`+3.386e-5` constant factor). Aligning $hc$ and `float64` component evaluation lowers relative error to $\le 1.68 \times 10^{-14}$.
