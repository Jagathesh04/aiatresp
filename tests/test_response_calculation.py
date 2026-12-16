"""Integration test for AIA response generation."""

from pathlib import Path
import numpy as np
import pytest
from aiatresp import aia_response, ResponseRequest


def test_aia_response_small_grid():
    resp = aia_response(
        obstime="2017-01-01T00:00:00",
        channels=(171, 193),
        logt_start=5.5,
        logt_stop=6.5,
        logt_step=0.1,
    )

    assert resp.channels == ("A171", "A193")
    assert len(resp.logt) == 11
    assert resp.response.shape == (2, 11)
    assert np.all(resp.response >= 0)
    idx_171 = 0
    max_logt_171 = resp.logt[np.argmax(resp.response[idx_171, :])]
    assert 5.7 <= max_logt_171 <= 6.1


def test_version_matched_response_table_v9_and_v10c():
    """Verify historical calibration versions use their matched response table instead of V10c."""
    resp_v9 = aia_response(
        obstime="2020-07-06T21:54:52",
        channels=(94, 171),
        logt_start=4.0,
        logt_stop=9.0,
        logt_step=0.05,
    )
    assert resp_v9.provenance.get("response_table_file") == "aia_V9_20200706_215452_response_table.txt"

    resp_v10a = aia_response(
        obstime="2020-10-28T18:00:00",
        channels=(193,),
        logt_start=4.0,
        logt_stop=9.0,
        logt_step=0.05,
    )
    assert resp_v10a.provenance.get("response_table_file") == "aia_V10_20201028_180000_response_table.txt"

    # Compare against official V10c at identical timestamp to ensure V9/V10a do not silently use V10c
    resp_v9_with_v10c = aia_response(
        obstime="2020-07-06T21:54:52",
        calibration_version=10,
        channels=(94, 171),
        logt_start=4.0,
        logt_stop=9.0,
        logt_step=0.05,
    )
    assert resp_v9_with_v10c.provenance.get("response_table_file") == "aia_V10_20201119_190000_response_table.txt"
    rel_94 = np.max(np.abs(resp_v9.response[0] - resp_v9_with_v10c.response[0]) / resp_v9.response[0])
    assert rel_94 > 0.05


def test_explicit_local_correction_table_and_native_grid(tmp_path: Path):
    """Verify explicit correction_table file paths work and native logT grid avoids float32 shift."""
    ssw_v9_tbl = Path(r"C:\ssw\sdo\aia\response\aia_V9_20200706_215452_response_table.txt")
    if not ssw_v9_tbl.exists():
        pytest.skip("Local SSW tree unavailable for explicit table path test")

    resp = aia_response(
        obstime="2020-07-06T21:54:52",
        calibration_version=9,
        correction_table=ssw_v9_tbl,
        channels=(131,),
        logt_start=4.0,
        logt_stop=9.0,
        logt_step=0.05,
    )
    assert resp.response.shape == (1, 101)
    assert np.isfinite(resp.response).all()


