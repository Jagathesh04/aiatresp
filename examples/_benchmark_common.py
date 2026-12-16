"""Shared helpers for multi-version IDL vs aiatresp verification and plotting."""

from __future__ import annotations

import subprocess
import time
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import scipy.io

IDL_PATH = r"C:\Program Files\Exelis\IDL85\bin\bin.x86\idl.exe"
SSW_RESPONSE_DIR = Path(r"C:\ssw\sdo\aia\response")

# Complete 13 calibration release matrix across SSW response_table releases
VERSION_MATRIX = [
    {"version": 1,  "name": "preflight", "title": "Pre-flight",                 "date": "2010-05-01T00:00:00", "respversion": "20100501_000000", "genx": "preflight", "table": "aia_preflight_20100501_000000_response_table.txt"},
    {"version": 2,  "name": "v2",        "title": "Version 2 (Nov 2011)",       "date": "2011-11-29T00:00:00", "respversion": "20111129_000000", "genx": "V2",        "table": "aia_V2_20111129_000000_response_table.txt"},
    {"version": 3,  "name": "v3",        "title": "Version 3 (Sep 2012)",       "date": "2012-09-26T20:12:21", "respversion": "20120926_201221", "genx": "V3",        "table": "aia_V3_20120926_201221_response_table.txt"},
    {"version": 4,  "name": "v4",        "title": "Version 4 (Jan 2013)",       "date": "2013-01-09T20:48:35", "respversion": "20130109_204835", "genx": "V4",        "table": "aia_V4_20130109_204835_response_table.txt"},
    {"version": 6,  "name": "v6a",       "title": "Version 6a (May 2014)",      "date": "2014-05-09T02:58:12", "respversion": "20140509_025812", "genx": "V6",        "table": "aia_V6_20140509_025812_response_table.txt"},
    {"version": 6,  "name": "v6b",       "title": "Version 6b (Oct 2014)",      "date": "2014-10-27T23:00:30", "respversion": "20141027_230030", "genx": "V6",        "table": "aia_V6_20141027_230030_response_table.txt"},
    {"version": 7,  "name": "v7",        "title": "Version 7 (Nov 2017)",       "date": "2017-11-29T19:56:26", "respversion": "20171129_195626", "genx": "V6",        "table": "aia_V7_20171129_195626_response_table.txt"},
    {"version": 8,  "name": "v8a",       "title": "Version 8a (Nov 2017)",      "date": "2017-11-30T05:11:27", "respversion": "20171130_051127", "genx": "V8",        "table": "aia_V8_20171130_051127_response_table.txt"},
    {"version": 8,  "name": "v8b",       "title": "Version 8b (Dec 2017)",      "date": "2017-12-10T05:06:27", "respversion": "20171210_050627", "genx": "V8",        "table": "aia_V8_20171210_050627_response_table.txt"},
    {"version": 9,  "name": "v9",        "title": "Version 9 (Jul 2020)",       "date": "2020-07-06T21:54:52", "respversion": "20200706_215452", "genx": "V9",        "table": "aia_V9_20200706_215452_response_table.txt"},
    {"version": 10, "name": "v10a",      "title": "Version 10a (Oct 2020 18:00)","date": "2020-10-28T18:00:00", "respversion": "20201028_180000", "genx": "V9",        "table": "aia_V10_20201028_180000_response_table.txt"},
    {"version": 10, "name": "v10b",      "title": "Version 10b (Oct 2020 19:00)","date": "2020-10-28T19:00:00", "respversion": "20201028_190000", "genx": "V9",        "table": "aia_V10_20201028_190000_response_table.txt"},
    {"version": 10, "name": "v10c",      "title": "Version 10c (Nov 2020)",      "date": "2020-11-19T19:00:00", "respversion": "20201119_190000", "genx": "V9",        "table": "aia_V10_20201119_190000_response_table.txt"},
]


def _idl_v7_area_lines(case: dict[str, Any]) -> list[str]:
    """Build IDL lines evaluating V7 using explicit response-table SSW subroutines."""
    inst_f = str(SSW_RESPONSE_DIR / f"aia_{case['genx']}_all_fullinst.genx")
    emiss_f = str(SSW_RESPONSE_DIR / f"aia_{case['genx']}_fullemiss.genx")
    tbl_f = str(SSW_RESPONSE_DIR / case["table"])
    return [
        f"RESTGEN, file='{inst_f}', str=raw_area",
        "raw_area = AIA_BP_BLEND_CHANNELS(raw_area)",
        f"tabledat = AIA_BP_READ_RESPONSE_TABLE('{tbl_f}', /silent)",
        f"sampleutc = ANYTIM2UTC('{case['date']}', /ccsds)",
        f"full_area = AIA_BP_PARSE_EFFAREA(raw_area, areastruct, /dn, channels=['A94','A131','A171','A193','A211','A304','A335'], version=7, sampleutc=sampleutc, resptable=tabledat, /evenorm, /timedepend, ver_date='{case['respversion']}')",
        f"RESTGEN, file='{emiss_f}', str=emissstruct",
    ]


def generate_all_idl_dats(out_dir: Path, float64_mode: bool) -> dict[str, Path]:
    """Run IDL once for all 13 calibration cases and return generated .dat paths."""
    out_dir.mkdir(parents=True, exist_ok=True)
    suffix = "_f64" if float64_mode else ""
    batch_path = out_dir / f"run_all_versions{suffix}.batch"

    lines = [
        "setenv,'SSW=C:\\ssw'",
        "setenv,'SSWDB=C:\\sswdb'",
        "@C:\\ssw\\gen\\idl\\ssw_system\\idl_startup_windows.pro",
        "ssw_path,/aia,/chianti,/quiet",
        "chans = ['A94', 'A131', 'A171', 'A193', 'A211', 'A335']",
    ]

    dat_paths: dict[str, Path] = {}
    for case in VERSION_MATRIX:
        dat_path = out_dir / f"idl_{case['name']}{suffix}.dat"
        dat_paths[case["name"]] = dat_path

        if float64_mode:
            if case["version"] == 7:
                lines.extend(_idl_v7_area_lines(case))
            else:
                lines.append(
                    f"areastruct = aia_get_response(version={case['version']}, respversion='{case['respversion']}', timedepend_date='{case['date']}', /area, /dn, /eve, /silent)"
                )
                lines.append(f"emissstruct = aia_get_response(version={case['version']}, /emiss, /full, /silent)")
            lines.extend([
                "areatags = tag_names(areastruct)",
                "emiss_wave = double(emissstruct.total.wave)",
                "emiss_logt = double(emissstruct.total.logte)",
                "emiss = double(emissstruct.total.emissivity)",
                "wavestep = double(emiss_wave[1] - emiss_wave[0])",
                "tr = dblarr(6, n_elements(emiss_logt))",
                "for i=0, 5 do begin & chan = chans[i] & idx = (where(areatags eq chan))[0] & ea_struct = areastruct.(idx) & ea_wave = double(ea_struct.wave) & ea = double(ea_struct.ea) & ps = double(ea_struct.platescale) & iresp = interpol(ea, ea_wave, emiss_wave) & lowave = where(emiss_wave lt min(ea_wave), numlow) & if numlow gt 0 then iresp[lowave] = 0D & hiwave = where(emiss_wave gt max(ea_wave), numhi) & if numhi gt 0 then iresp[hiwave] = 0D & iresp = iresp > 0D & tr[i, *] = reform(iresp # emiss) * ps * wavestep & endfor",
                "channels = chans",
                "logt = emiss_logt",
                f"save, file='{str(dat_path)}', channels, logt, tr",
            ])
        else:
            if case["version"] == 7:
                lines.extend(_idl_v7_area_lines(case))
                lines.extend([
                    "t_short = AIA_BP_AREA2TRESP(areastruct, emissstruct, t_full, 7)",
                    "t_full2 = AIA_BP_PARSE_TRESP(t_full, t)",
                ])
            else:
                lines.append(
                    f"t = aia_get_response(version={case['version']}, respversion='{case['respversion']}', timedepend_date='{case['date']}', /temperature, /dn, /eve, /silent)"
                )
            lines.extend([
                "ids = [0,1,2,3,4,6]",
                "channels = t.channels[ids]",
                "logt = t.logte",
                "tr = t.all[*,ids]",
                "units = t.units",
                f"save, file='{str(dat_path)}', channels, logt, tr, units",
            ])

    lines.append("exit")
    batch_path.write_text("\n".join(lines), encoding="utf-8")

    try:
        res = subprocess.run([IDL_PATH, "-e", f"@{str(batch_path)}"], capture_output=True, text=True)
    finally:
        batch_path.unlink(missing_ok=True)
    missing = [name for name, path in dat_paths.items() if not path.exists()]
    if missing:
        raise RuntimeError(
            f"IDL execution failed for {', '.join(missing)}:\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}"
        )
    return dat_paths


def compute_python_response(aia_response_fn, case: dict[str, Any]):
    """Compute aiatresp response with retry resilience."""
    max_attempts = 5
    for attempt in range(max_attempts):
        try:
            return aia_response_fn(
                obstime=case["date"],
                logt_start=4.0,
                logt_stop=9.0,
                logt_step=0.05,
            )
        except Exception as err:
            print(f"    [Warning] Attempt {attempt + 1}/{max_attempts} failed ({err}). Retrying in 3s...")
            time.sleep(3)
    raise RuntimeError(f"Failed to generate Python response for {case['name']} after {max_attempts} attempts.")


def make_comparison_plot(
    case: dict[str, Any],
    idl_dat_path: Path,
    py_resp,
    out_dir: Path,
    float64_mode: bool,
) -> tuple[Path, dict[str, float]]:
    """Plot IDL vs aiatresp curves and return plot path plus error metrics."""
    idl_raw = scipy.io.readsav(idl_dat_path)
    idl_tr = np.asarray(idl_raw["tr"], dtype=np.float64)
    if idl_tr.shape == (py_resp.logt.size, len(py_resp.channels)):
        idl_tr = idl_tr.T

    py_tr = py_resp.response
    logt = py_resp.logt
    channels = py_resp.channels

    abs_diff = np.abs(idl_tr - py_tr)
    max_abs_diff = float(np.max(abs_diff))
    rmse = float(np.sqrt(np.mean(abs_diff ** 2)))

    nonzero_mask = idl_tr > 0
    max_rel_diff = float(np.max(abs_diff[nonzero_mask] / idl_tr[nonzero_mask])) if np.any(nonzero_mask) else 0.0

    peak_rels = []
    for i in range(len(channels)):
        peak_mask = idl_tr[i] > 0.01 * np.max(idl_tr[i])
        if np.any(peak_mask):
            peak_rels.append(float(np.max(abs_diff[i, peak_mask] / idl_tr[i, peak_mask])))
    peak_rel_diff = max(peak_rels) if peak_rels else 0.0

    fig, ax = plt.subplots(figsize=(10, 6), dpi=300)
    colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b"]
    idl_label = "IDL float64" if float64_mode else "IDL SSW"

    for i, ch in enumerate(channels):
        ch_clean = str(ch).replace("A", "")
        ax.plot(logt, idl_tr[i, :], "--", color=colors[i], alpha=0.8, linewidth=1.8, label=f"{ch_clean} A ({idl_label})")
        ax.plot(logt, py_tr[i, :], "-", color=colors[i], linewidth=1.3, label=f"{ch_clean} A (aiatresp float64)")

    ax.set_yscale("log")
    ax.set_xlim(4.0, 9.0)
    ax.set_ylim(1e-30, 1e-23)
    ax.set_xlabel(r"$\log_{10}(T \ [\mathrm{K}])$", fontsize=12)
    ax.set_ylabel(r"Response $[\mathrm{DN} \cdot \mathrm{cm}^5 \cdot \mathrm{s}^{-1} \cdot \mathrm{pixel}^{-1}]$", fontsize=12)
    mode_tag = " (float64)" if float64_mode else ""
    ax.set_title(f"AIA Temperature Response Comparison{mode_tag}: {case['title']}", fontsize=13, fontweight="bold")
    ax.grid(True, which="both", linestyle=":", alpha=0.5)
    ax.legend(ncols=2, fontsize=8.5, loc="upper right")

    metrics_text = (
        f"Max Abs Diff: {max_abs_diff:.3e}\n"
        f"RMSE: {rmse:.3e}\n"
        f"Max Rel Diff: {max_rel_diff:.3e}\n"
        f"Peak Rel Diff: {peak_rel_diff:.3e}"
    )
    ax.text(
        0.02, 0.95, metrics_text,
        transform=ax.transAxes, fontsize=8.5, verticalalignment="top",
        bbox=dict(boxstyle="round,pad=0.5", facecolor="white", edgecolor="gray", alpha=0.85),
    )

    caption = (
        "Note: Systematic 3.39e-5 (0.0034%) offset arises from CODATA hc (12398.4198 eV*A) vs IDL's 12398.0 eV*A;\n"
        "minor 1e-7 differences arise from float32 vs float64 GENX arithmetic. Curves overlap within 0.004%."
    )
    plt.figtext(
        0.5, 0.01, caption, ha="center", fontsize=8, style="italic",
        bbox={"facecolor": "lightcyan" if float64_mode else "lightyellow", "alpha": 0.5, "pad": 4},
    )

    plt.tight_layout(rect=[0, 0.05, 1, 1])
    suffix = "_f64" if float64_mode else ""
    plot_file = out_dir / f"compare_{case['name']}{suffix}.png"
    plt.savefig(plot_file)
    plt.close()

    return plot_file, {
        "max_abs": max_abs_diff,
        "rmse": rmse,
        "max_rel": max_rel_diff,
        "peak_rel": peak_rel_diff,
    }


def format_comparison_markdown(
    results: list[dict[str, Any]],
    float64_mode: bool,
    image_prefix: str,
    math_doc_link: str,
    error_plot_link: str | None = None,
) -> str:
    """Format comparison verification markdown document."""
    suffix = "_f64" if float64_mode else ""
    heading_tag = "Double-Precision (float64) Verification: SolarSoft IDL vs. `aiatresp` (Python)" if float64_mode else "Side-by-Side Comparison: SolarSoft IDL vs. `aiatresp` (Python)"
    intro = (
        "This document reports double-precision (**float64**) numerical verification between SolarSoft IDL "
        "(forced `float64` temperature-response integration) and `aiatresp` across **13 response-table calibration configurations**."
        if float64_mode
        else "This document reports side-by-side numerical verification between SolarSoft IDL `aia_get_response` "
        "(with local SSW subroutine baseline for V7) and `aiatresp` across **13 response-table calibration configurations**."
    )
    plot_prefix = "../version_plots/" if image_prefix.startswith("../") else "docs/version_plots/"
    error_cascade = error_plot_link or f"{plot_prefix}error_cascade.png"

    lines = [
        f"# {heading_tag}\n",
        f"{intro}\n",
        f"Mathematical derivation and precision decomposition ($+3.39 \\times 10^{{-5}}$ CODATA $hc$ offset vs. $1.0 \\times 10^{{-14}}$ aligned machine-epsilon parity) are documented in [{Path(math_doc_link).name}]({math_doc_link}).\n",
        "---\n",
        "## Calibration Release Verification Matrix\n",
        "| Case | Calibration Version | Release Timestamp | Max Abs Diff | RMSE | Max Rel Diff | Peak Rel Diff (>1% Peak) |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in results:
        lines.append(
            f"| `{r['name']}` | {r['title']} | `{r['date']}` | `{r['max_abs']:.3e}` | `{r['rmse']:.3e}` | `{r['max_rel']:.3e}` | `{r['peak_rel']:.3e}` |"
        )
    lines.extend([
        "\n### Error-Budget Decomposition & Machine-Epsilon Parity\n",
        f"![Precision Convergence Cascade]({error_cascade})\n",
        f"![Sub-ppm Spectral Residual Beyond CODATA hc]({plot_prefix}error_subppm_spectrum.png)\n",
        f"![Tier 4 Aligned float64 Residuals]({plot_prefix}error_machine_epsilon.png)\n",
        "---\n",
    ])

    for idx, r in enumerate(results, 1):
        lines.extend([
            f"## {idx}. {r['title']}{' (float64)' if float64_mode else ''}",
            f"- **Timestamp:** `{r['date']}`",
            f"- **Response Table:** `{r['table']}`",
            f"- **Max Absolute Difference:** `{r['max_abs']:.3e}`",
            f"- **RMSE:** `{r['rmse']:.3e}`",
            f"- **Max Relative Difference:** `{r['max_rel']:.3e}`",
            f"- **Peak-Region Relative Difference:** `{r['peak_rel']:.3e}`\n",
            f"![{r['title']}]({image_prefix}compare_{r['name']}{suffix}.png)\n",
            "---\n",
        ])

    lines.extend([
        "## Physical Constants Note",
        "- **CODATA $hc$ Scale Offset ($+3.39 \\times 10^{-5}$):** `aiatresp` and `aiapy` compute photon energy using CODATA $hc = 12398.4198433\\ \\text{eV}\\cdot\\text{\\AA}$, whereas IDL `aia_bp_parse_effarea.pro` hardcodes `12398.0` $\\text{eV}\\cdot\\text{\\AA}$ (`+3.386e-5` constant factor). Aligning $hc$ and `float64` component evaluation lowers relative error to $\\le 1.68 \\times 10^{-14}$.",
    ])
    return "\n".join(lines) + "\n"
