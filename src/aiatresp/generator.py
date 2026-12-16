"""Python-native AIA response calculation."""

from __future__ import annotations

from datetime import datetime, timezone
import importlib.metadata
import inspect
import os
from pathlib import Path
import shutil
from typing import Any

import numpy as np
from tqdm import tqdm

from .catalog import parse_calibration_version
from .models import AIAResponse, ResponseRequest


def resolve_table_calibration_version(correction_table: Any, effective_version: int | str) -> int:
    """Resolve the integer VER_NUM to pass to aiapy >= 0.12 from the loaded correction table."""
    base_ver, _ = parse_calibration_version(effective_version)
    desired = 1 if base_ver == "preflight" else int(base_ver)
    if "VER_NUM" in getattr(correction_table, "colnames", ()):
        available = {int(v) for v in correction_table["VER_NUM"]}
        if available:
            return desired if desired in available else max(available)
    return desired


def _configure_sunpy_cache() -> None:
    """Configure SunPy and Matplotlib cache directories before module import."""
    from .config import get_cache_dir
    runtime_cache = get_cache_dir() / "sunpy"
    runtime_cache.mkdir(parents=True, exist_ok=True)
    os.environ["LOCALAPPDATA"] = str(runtime_cache)
    os.environ.setdefault("SUNPY_CONFIGDIR", str(runtime_cache / "config"))
    os.environ.setdefault("SUNPY_DOWNLOADDIR", str(runtime_cache / "downloads"))
    os.environ.setdefault("MPLCONFIGDIR", str(get_cache_dir() / "matplotlib"))


# Configure cache directories before any SunPy/aiapy imports
_configure_sunpy_cache()


def _normalize_utc_isot(obstime: str) -> str:
    """Normalize an ISO timestamp string to UTC naive ISO format for astropy Time."""
    s = str(obstime).strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return s.replace("+00:00", "")
    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt.isoformat()


class AIAResponseGenerator:
    """Generate AIA temperature responses using aiapy, SunPy GENX readers, and NumPy."""

    def __init__(self, request: ResponseRequest):
        request.validate()
        self.request = request
        self._ensure_files()

    def _ensure_files(self) -> None:
        from .downloader import download_file
        from .config import get_cache_dir
        from .catalog import SOHO_RESPONSE_URL, resolve_genx_filenames, resolve_response_table_filename

        cache_dir = get_cache_dir()
        eff_version = self.request.effective_calibration_version()
        emiss_name, inst_name = resolve_genx_filenames(eff_version)

        if self.request.emissivity_file is None:
            dest = cache_dir / emiss_name
            download_file(f"{SOHO_RESPONSE_URL}{emiss_name}", dest)
            self.emissivity_file = dest
        else:
            self.emissivity_file = self.request.emissivity_file

        if self.request.instrument_file is None:
            dest = cache_dir / inst_name
            download_file(f"{SOHO_RESPONSE_URL}{inst_name}", dest)
            self.instrument_file = dest
        else:
            self.instrument_file = self.request.instrument_file

        if self.request.correction_table is None:
            if self.request.calibration_version is None and self.request.response_version is None:
                table_name = resolve_response_table_filename(
                    None,
                    observation_time=self.request.observation_time,
                )
            else:
                table_name = resolve_response_table_filename(
                    self.request.calibration_version if self.request.calibration_version is not None else eff_version,
                    observation_time=self.request.observation_time,
                    response_version=self.request.response_version,
                )
            dest = cache_dir / table_name
            download_file(f"{SOHO_RESPONSE_URL}{table_name}", dest)
            self.correction_table_file = dest
            self.response_table_filename = table_name
        else:
            self.correction_table_file = self.request.correction_table
            self.response_table_filename = self.request.correction_table.name

    @staticmethod
    def _versions() -> dict[str, str]:
        return {name: importlib.metadata.version(name) for name in ("numpy", "astropy", "aiapy", "scipy")}

    def _load_correction_table(self):
        try:
            from aiapy.calibrate.utils import get_correction_table
        except ImportError:
            from aiapy.calibrate.util import get_correction_table
        return get_correction_table(source=str(self.correction_table_file))

    def generate(self) -> AIAResponse:
        """Generate the full response grid without any IDL dependency."""
        from sunpy.io.special.genx import read_genx
        import astropy.units as u
        from aiapy.response import Channel
        from astropy.time import Time

        print("Loading large IDL GENX emissivity file (this may take 1-2 minutes)...")
        emiss_data = read_genx(str(self.emissivity_file))

        emiss_wave = np.asarray(emiss_data["TOTAL"]["WAVE"], dtype=np.float64)
        emiss_logt = np.asarray(emiss_data["TOTAL"]["LOGTE"], dtype=np.float64)
        emiss_spectrum = np.asarray(emiss_data["TOTAL"]["EMISSIVITY"], dtype=np.float64)

        if emiss_spectrum.shape == (emiss_wave.size, emiss_logt.size):
            emiss_spectrum = emiss_spectrum.T

        wavestep = emiss_wave[1] - emiss_wave[0]
        correction_table = self._load_correction_table()
        eff_version = self.request.effective_calibration_version()
        supports_cal_version = "calibration_version" in inspect.signature(Channel.wavelength_response).parameters
        table_cal_version = (
            resolve_table_calibration_version(correction_table, eff_version)
            if supports_cal_version
            else None
        )
        obstime_obj = (
            Time(_normalize_utc_isot(self.request.observation_time), scale="utc")
            if self.request.observation_time
            else None
        )

        native_output = np.empty((emiss_logt.size, len(self.request.channels)), dtype=np.float64)

        def _reset_astropy_cache() -> None:
            try:
                from astropy.utils.data import clear_download_cache, _get_download_cache_loc
                clear_download_cache()
                cache_loc = Path(_get_download_cache_loc())
                if cache_loc.parent.exists():
                    shutil.rmtree(cache_loc.parent, ignore_errors=True)
            except Exception:
                pass

        def process_channel(idx: int, channel_angstrom: int):
            def _run():
                c = Channel(channel_angstrom * u.angstrom, instrument_file=str(self.instrument_file))
                wr_kwargs: dict[str, Any] = {
                    "obstime": obstime_obj,
                    "include_eve_correction": self.request.include_eve_correction,
                    "include_crosstalk": self.request.include_crosstalk,
                    "correction_table": correction_table,
                }
                if supports_cal_version:
                    wr_kwargs["calibration_version"] = table_cal_version
                response = c.wavelength_response(**wr_kwargs)

                native_wavelength = c.wavelength.to_value(u.angstrom)
                values = np.asarray(response.value, dtype=np.float64)

                iresponse = np.interp(emiss_wave, native_wavelength, values, left=0.0, right=0.0)
                iresponse = np.clip(iresponse, 0.0, None)

                channel_resp = np.sum(iresponse[np.newaxis, :] * emiss_spectrum, axis=1)
                return idx, channel_resp * self.request.pixel_solid_angle_sr * wavestep

            try:
                return _run()
            except ValueError as err:
                msg = str(err).lower()
                if "hash" in msg or "download" in msg or "cache" in msg:
                    _reset_astropy_cache()
                    return _run()
                raise
            except Exception:
                _reset_astropy_cache()
                return _run()

        from concurrent.futures import ThreadPoolExecutor, as_completed

        with ThreadPoolExecutor() as executor:
            futures = [executor.submit(process_channel, i, ch) for i, ch in enumerate(self.request.channels)]
            for future in tqdm(as_completed(futures), total=len(futures), desc="Calculating Channels", unit="channel"):
                idx, result = future.result()
                native_output[:, idx] = result

        user_temperature = self.request.temperatures()
        user_logt = np.log10(user_temperature)

        # GENX LOGTE grids are stored as float32 (up to 3.8e-7 dex quantization from exact
        # decimal grids such as 4.00..9.00); avoid spurious re-interpolation when grids match.
        if user_logt.shape == emiss_logt.shape and np.allclose(user_logt, emiss_logt, atol=1e-6, rtol=0.0):
            output = native_output.T.copy()
        else:
            output = np.empty((len(self.request.channels), user_logt.size), dtype=np.float64)
            for index in range(len(self.request.channels)):
                output[index, :] = np.interp(user_logt, emiss_logt, native_output[:, index], left=0.0, right=0.0)

        provenance: dict[str, Any] = self.request.provenance()
        provenance.update({
            "engine": "aiapy + scipy + NumPy",
            "package_versions": self._versions(),
            "calibration_version": self.request.effective_calibration_version(),
            "emissivity_file_name": self.emissivity_file.name,
            "instrument_file_name": self.instrument_file.name,
            "response_table_file": self.response_table_filename,
            "photon_energy_constant": "CODATA_hc",
            "precision": "float64",
            "integration": "Wavelength interpolation onto CHIANTI grid and rectangular summation",
            "spectrum": "Pre-computed CHIANTI emissivity from IDL GENX file",
            "observation_time": self.request.observation_time,
        })

        result = AIAResponse(
            channels=tuple(f"A{channel}" for channel in self.request.channels),
            logt=user_logt,
            response=output,
            units="DN cm^5 s^-1 pix^-1",
            provenance=provenance,
        )
        result.validate()
        return result
