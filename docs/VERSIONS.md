# AIA Temperature Response - Calibration Version Verification Matrix

Each of the 13 response-table calibration configurations tested against SolarSoft (`SSW`) IDL (`float32` temperature integration and forced `float64` temperature integration) achieves visual overlap across every curve, with maximum relative difference of `3.493e-5`--`3.494e-5` (`0.00349%`) and peak-region relative difference of `3.491e-5`--`3.492e-5`.

- Standard IDL (`float32`) summary tables: [COMPARISON.md](../COMPARISON.md)
- Forced `float64` IDL summary tables: [COMPARISON_F64.md](f64/COMPARISON_F64.md)
- Mathematical derivation and `1e-14` equivalence proof: [MATHEMATICAL_VERIFICATION.md](MATHEMATICAL_VERIFICATION.md)

## Error-Budget Decomposition & Machine-Epsilon Parity

![Precision Convergence Cascade](version_plots/error_cascade.png)

![Sub-ppm Spectral Residual Beyond CODATA hc](version_plots/error_subppm_spectrum.png)

![Tier 4 Aligned float64 Residuals](version_plots/error_machine_epsilon.png)

---

## Side-by-Side Calibration Comparison Plots (Standard IDL vs. Forced `float64` IDL)

### 1. Pre-flight (`2010-05-01T00:00:00` | `aia_preflight_20100501_000000_response_table.txt`)
| Standard IDL vs. `aiatresp` | Forced `float64` IDL vs. `aiatresp` |
|---|---|
| ![Pre-flight Standard](version_plots/compare_preflight.png) | ![Pre-flight float64](version_plots/f64/compare_preflight_f64.png) |

### 2. Version 2 (`2011-11-29T00:00:00` | `aia_V2_20111129_000000_response_table.txt`)
| Standard IDL vs. `aiatresp` | Forced `float64` IDL vs. `aiatresp` |
|---|---|
| ![Version 2 Standard](version_plots/compare_v2.png) | ![Version 2 float64](version_plots/f64/compare_v2_f64.png) |

### 3. Version 3 (`2012-09-26T20:12:21` | `aia_V3_20120926_201221_response_table.txt`)
| Standard IDL vs. `aiatresp` | Forced `float64` IDL vs. `aiatresp` |
|---|---|
| ![Version 3 Standard](version_plots/compare_v3.png) | ![Version 3 float64](version_plots/f64/compare_v3_f64.png) |

### 4. Version 4 (`2013-01-09T20:48:35` | `aia_V4_20130109_204835_response_table.txt`)
| Standard IDL vs. `aiatresp` | Forced `float64` IDL vs. `aiatresp` |
|---|---|
| ![Version 4 Standard](version_plots/compare_v4.png) | ![Version 4 float64](version_plots/f64/compare_v4_f64.png) |

### 5. Version 6a (`2014-05-09T02:58:12` | `aia_V6_20140509_025812_response_table.txt`)
| Standard IDL vs. `aiatresp` | Forced `float64` IDL vs. `aiatresp` |
|---|---|
| ![Version 6a Standard](version_plots/compare_v6a.png) | ![Version 6a float64](version_plots/f64/compare_v6a_f64.png) |

### 6. Version 6b (`2014-10-27T23:00:30` | `aia_V6_20141027_230030_response_table.txt`)
| Standard IDL vs. `aiatresp` | Forced `float64` IDL vs. `aiatresp` |
|---|---|
| ![Version 6b Standard](version_plots/compare_v6b.png) | ![Version 6b float64](version_plots/f64/compare_v6b_f64.png) |

### 7. Version 7 (`2017-11-29T19:56:26` | `aia_V7_20171129_195626_response_table.txt`)
| Standard IDL vs. `aiatresp` | Forced `float64` IDL vs. `aiatresp` |
|---|---|
| ![Version 7 Standard](version_plots/compare_v7.png) | ![Version 7 float64](version_plots/f64/compare_v7_f64.png) |

### 8. Version 8a (`2017-11-30T05:11:27` | `aia_V8_20171130_051127_response_table.txt`)
| Standard IDL vs. `aiatresp` | Forced `float64` IDL vs. `aiatresp` |
|---|---|
| ![Version 8a Standard](version_plots/compare_v8a.png) | ![Version 8a float64](version_plots/f64/compare_v8a_f64.png) |

### 9. Version 8b (`2017-12-10T05:06:27` | `aia_V8_20171210_050627_response_table.txt`)
| Standard IDL vs. `aiatresp` | Forced `float64` IDL vs. `aiatresp` |
|---|---|
| ![Version 8b Standard](version_plots/compare_v8b.png) | ![Version 8b float64](version_plots/f64/compare_v8b_f64.png) |

### 10. Version 9 (`2020-07-06T21:54:52` | `aia_V9_20200706_215452_response_table.txt`)
| Standard IDL vs. `aiatresp` | Forced `float64` IDL vs. `aiatresp` |
|---|---|
| ![Version 9 Standard](version_plots/compare_v9.png) | ![Version 9 float64](version_plots/f64/compare_v9_f64.png) |

### 11. Version 10a (`2020-10-28T18:00:00` | `aia_V10_20201028_180000_response_table.txt`)
| Standard IDL vs. `aiatresp` | Forced `float64` IDL vs. `aiatresp` |
|---|---|
| ![Version 10a Standard](version_plots/compare_v10a.png) | ![Version 10a float64](version_plots/f64/compare_v10a_f64.png) |

### 12. Version 10b (`2020-10-28T19:00:00` | `aia_V10_20201028_190000_response_table.txt`)
| Standard IDL vs. `aiatresp` | Forced `float64` IDL vs. `aiatresp` |
|---|---|
| ![Version 10b Standard](version_plots/compare_v10b.png) | ![Version 10b float64](version_plots/f64/compare_v10b_f64.png) |

### 13. Version 10c (`2020-11-19T19:00:00` | `aia_V10_20201119_190000_response_table.txt`)
| Standard IDL vs. `aiatresp` | Forced `float64` IDL vs. `aiatresp` |
|---|---|
| ![Version 10c Standard](version_plots/compare_v10c.png) | ![Version 10c float64](version_plots/f64/compare_v10c_f64.png) |
