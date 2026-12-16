"""Generate side-by-side float64 comparison graphs for all 13 AIA calibration releases."""

from __future__ import annotations

import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR / "src"))
sys.path.insert(0, str(Path(__file__).parent))

from aiatresp import aia_response
from _benchmark_common import (
    VERSION_MATRIX,
    compute_python_response,
    format_comparison_markdown,
    generate_all_idl_dats,
    make_comparison_plot,
)

F64_DIR = BASE_DIR / "docs" / "f64"
PLOTS_F64_DIR = BASE_DIR / "docs" / "version_plots" / "f64"


def main() -> None:
    print("=" * 80)
    print("Generating Float64 Comparison Graphs for All 13 AIA Calibration Versions")
    print("=" * 80)

    F64_DIR.mkdir(parents=True, exist_ok=True)
    print("Running SSW IDL float64 reference batch for all 13 versions...")
    dat_paths = generate_all_idl_dats(PLOTS_F64_DIR, float64_mode=True)

    results = []
    for case in VERSION_MATRIX:
        print(f"\nProcessing {case['title']} in float64 (Date: {case['date']})...")
        py_resp = compute_python_response(aia_response, case)
        plot_file, metrics = make_comparison_plot(
            case, dat_paths[case["name"]], py_resp, PLOTS_F64_DIR, float64_mode=True
        )
        print(f"  - Plot saved to: {plot_file.name} | Max Rel: {metrics['max_rel']:.3e}")
        results.append({**case, **metrics})

    root_md = format_comparison_markdown(
        results,
        float64_mode=True,
        image_prefix="docs/version_plots/f64/",
        math_doc_link="docs/MATHEMATICAL_VERIFICATION.md",
    )
    docs_md = format_comparison_markdown(
        results,
        float64_mode=True,
        image_prefix="../version_plots/f64/",
        math_doc_link="../MATHEMATICAL_VERIFICATION.md",
    )
    (BASE_DIR / "COMPARISON_F64.md").write_text(root_md, encoding="utf-8")
    (F64_DIR / "COMPARISON_F64.md").write_text(docs_md, encoding="utf-8")

    print("\n" + "=" * 80)
    print("All 13 float64 version graphs generated and COMPARISON_F64.md updated cleanly.")
    print("=" * 80)


if __name__ == "__main__":
    main()
