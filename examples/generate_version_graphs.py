"""Generate side-by-side comparison graphs for all 13 AIA calibration releases (IDL vs aiatresp)."""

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

OUT_DIR = BASE_DIR / "docs" / "version_plots"


def main() -> None:
    print("=" * 80)
    print("Generating Comparison Graphs for All 13 AIA Calibration Versions")
    print("=" * 80)

    print("Running SSW IDL reference batch for all 13 versions...")
    dat_paths = generate_all_idl_dats(OUT_DIR, float64_mode=False)

    results = []
    for case in VERSION_MATRIX:
        print(f"\nProcessing {case['title']} (Date: {case['date']})...")
        py_resp = compute_python_response(aia_response, case)
        plot_file, metrics = make_comparison_plot(
            case, dat_paths[case["name"]], py_resp, OUT_DIR, float64_mode=False
        )
        print(f"  - Plot saved to: {plot_file.name} | Max Rel: {metrics['max_rel']:.3e}")
        results.append({**case, **metrics})

    comp_md = format_comparison_markdown(
        results,
        float64_mode=False,
        image_prefix="docs/version_plots/",
        math_doc_link="docs/MATHEMATICAL_VERIFICATION.md",
    )
    (BASE_DIR / "COMPARISON.md").write_text(comp_md, encoding="utf-8")

    print("\n" + "=" * 80)
    print("All 13 version graphs generated and COMPARISON.md updated cleanly.")
    print("=" * 80)


if __name__ == "__main__":
    main()
