"""Dynamic SSW AIA calibration catalog parser and version resolver."""

from __future__ import annotations

import json
import re
import time
import urllib.request
from datetime import datetime, timezone
from typing import Dict, List, Tuple

from .config import get_cache_dir

SSW_RESPONSE_URL = "https://hesperia.gsfc.nasa.gov/ssw/sdo/aia/response/"
SOHO_RESPONSE_URL = "https://soho.nascom.nasa.gov/solarsoft/sdo/aia/response/"
CATALOG_FILENAME = "catalog_cache.json"

DEFAULT_BUILTIN_CATALOG: List[Dict[str, str]] = [
    {"version": "preflight", "timestamp": "2010-05-01T00:00:00+00:00", "filename": "aia_preflight_20100501_000000_response_table.txt"},
    {"version": "2", "timestamp": "2011-11-29T00:00:00+00:00", "filename": "aia_V2_20111129_000000_response_table.txt"},
    {"version": "3", "timestamp": "2012-09-26T20:12:21+00:00", "filename": "aia_V3_20120926_201221_response_table.txt"},
    {"version": "4", "timestamp": "2013-01-09T20:48:35+00:00", "filename": "aia_V4_20130109_204835_response_table.txt"},
    {"version": "6", "timestamp": "2014-05-09T02:58:12+00:00", "filename": "aia_V6_20140509_025812_response_table.txt"},
    {"version": "6", "timestamp": "2014-10-27T23:00:30+00:00", "filename": "aia_V6_20141027_230030_response_table.txt"},
    {"version": "7", "timestamp": "2017-11-29T19:56:26+00:00", "filename": "aia_V7_20171129_195626_response_table.txt"},
    {"version": "8", "timestamp": "2017-11-30T05:11:27+00:00", "filename": "aia_V8_20171130_051127_response_table.txt"},
    {"version": "8", "timestamp": "2017-12-10T05:06:27+00:00", "filename": "aia_V8_20171210_050627_response_table.txt"},
    {"version": "9", "timestamp": "2020-07-06T21:54:52+00:00", "filename": "aia_V9_20200706_215452_response_table.txt"},
    {"version": "10", "timestamp": "2020-10-28T18:00:00+00:00", "filename": "aia_V10_20201028_180000_response_table.txt"},
    {"version": "10", "timestamp": "2020-10-28T19:00:00+00:00", "filename": "aia_V10_20201028_190000_response_table.txt"},
    {"version": "10", "timestamp": "2020-11-19T19:00:00+00:00", "filename": "aia_V10_20201119_190000_response_table.txt"},
]


def _parse_obstime(obstime: str | datetime) -> datetime:
    """Parse an ISO timestamp string or datetime into a UTC-aware datetime."""
    if isinstance(obstime, str):
        s = obstime.strip()
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        dt = datetime.fromisoformat(s)
    else:
        dt = obstime
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _entry_filename(item: Dict[str, str]) -> str:
    """Return the SSW response_table filename for a catalog entry."""
    if item.get("filename"):
        return item["filename"]
    ver = str(item["version"]).strip()
    dt = _parse_obstime(item["timestamp"])
    stamp = dt.strftime("%Y%m%d_%H%M%S")
    prefix = "preflight" if ver.lower() in ("preflight", "1", "v1") else f"V{ver.lstrip('Vv')}"
    return f"aia_{prefix}_{stamp}_response_table.txt"


def parse_calibration_version(version: int | str) -> Tuple[int | str, int | None]:
    """Parse calibration version inputs (e.g. 1, 'preflight', 10, 'v6a', '10b').

    Returns
    -------
    tuple
        ``(base_version, sub_index)`` where ``base_version`` is ``'preflight'`` or an
        integer in ``2..10`` and ``sub_index`` is a zero-based release suffix index
        (``'a' -> 0``, ``'b' -> 1``, ...) or ``None`` when omitted.
    """
    if isinstance(version, bool):
        raise ValueError(f"Invalid calibration_version type '{type(version).__name__}'.")

    if isinstance(version, str):
        v_clean = version.strip().lower()
        if v_clean == "preflight":
            return ("preflight", None)
        match = re.fullmatch(r"v?(\d+)([a-z])?", v_clean)
        if not match:
            raise ValueError(f"Invalid calibration_version '{version}'. Must be an integer, sub-version (e.g. 'v6a'), or 'preflight'.")
        v = int(match.group(1))
        sub_letter = match.group(2)
        sub_index = ord(sub_letter) - ord("a") if sub_letter else None
    elif isinstance(version, int):
        v = version
        sub_index = None
    else:
        raise ValueError(f"Invalid calibration_version type '{type(version).__name__}'.")

    if v < 1 or v > 10:
        raise ValueError(f"Unsupported calibration_version {version}. Valid versions are 1 to 10 or 'preflight'.")
    if v == 1:
        if sub_index not in (None, 0):
            raise ValueError(f"Unsupported calibration_version '{version}'.")
        return ("preflight", sub_index)
    return (v, sub_index)


def _normalize_catalog_version(ver_str: str) -> int | str:
    v_clean = str(ver_str).strip().lstrip("Vv")
    if v_clean.isdigit():
        val = int(v_clean)
        return "preflight" if val == 1 else val
    return v_clean.lower()


def fetch_remote_catalog() -> List[Dict[str, str]]:
    """Dynamically fetch and parse the SSW AIA calibration release catalog from primary/mirror NASA indices."""
    urls = [SOHO_RESPONSE_URL, SSW_RESPONSE_URL]
    last_err = None

    for url in urls:
        for attempt in range(2):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "aiatresp/0.1.3"})
                with urllib.request.urlopen(req, timeout=15) as resp:
                    html = resp.read().decode("utf-8", errors="ignore")

                pattern = r'(aia_([A-Za-z0-9]+)_(\d{8})_(\d{6})_response_table\.txt)'
                matches = re.findall(pattern, html)

                if not matches:
                    continue

                entries = []
                seen = set()

                for filename, ver_raw, dstr, tstr in matches:
                    dt = datetime.strptime(f"{dstr}{tstr}", "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
                    ver_clean = ver_raw.lstrip("Vv")
                    key = (ver_clean, dt.isoformat())
                    if key not in seen:
                        seen.add(key)
                        entries.append({"version": ver_clean, "timestamp": dt.isoformat(), "filename": filename})

                entries.sort(key=lambda x: datetime.fromisoformat(x["timestamp"]))
                return entries
            except Exception as e:
                last_err = e
                time.sleep(1 + attempt)

    raise RuntimeError(f"Failed to fetch remote catalog from all mirrors: {last_err}")


def get_ssw_catalog(refresh: bool = False) -> List[Dict[str, str]]:
    """Get the SSW calibration catalog dynamically from cache, remote network index, or built-in fallback."""
    cache_path = get_cache_dir() / CATALOG_FILENAME

    if not refresh and cache_path.exists():
        try:
            with cache_path.open("r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list) and len(data) > 0:
                    for item in data:
                        if "filename" not in item:
                            item["filename"] = _entry_filename(item)
                    return data
        except Exception:
            pass

    try:
        catalog = fetch_remote_catalog()
        with cache_path.open("w", encoding="utf-8") as f:
            json.dump(catalog, f, indent=2)
        return catalog
    except Exception:
        if cache_path.exists():
            try:
                with cache_path.open("r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list) and len(data) > 0:
                        for item in data:
                            if "filename" not in item:
                                item["filename"] = _entry_filename(item)
                        return data
            except Exception:
                pass
        return [dict(item) for item in DEFAULT_BUILTIN_CATALOG]


def _sorted_catalog_entries() -> List[Tuple[datetime, int | str, str]]:
    catalog = get_ssw_catalog()
    entries = []
    for item in catalog:
        entries.append((
            _parse_obstime(item["timestamp"]),
            _normalize_catalog_version(item["version"]),
            _entry_filename(item),
        ))
    entries.sort(key=lambda x: x[0])
    return entries


def resolve_calibration_version_from_date(obstime: str | datetime) -> int | str:
    """Dynamically resolve the exact AIA calibration version for a given observation timestamp."""
    dt = _parse_obstime(obstime)
    sorted_entries = _sorted_catalog_entries()

    if not sorted_entries or dt < sorted_entries[0][0]:
        return "preflight"

    selected_version = sorted_entries[0][1]
    for rel_time, ver, _ in sorted_entries:
        if rel_time <= dt:
            selected_version = ver
        else:
            break

    return selected_version


def resolve_response_table_filename(
    version: int | str | None,
    observation_time: str | datetime | None = None,
    response_version: str | None = None,
) -> str:
    """Resolve the exact SSW ``_response_table.txt`` filename for a calibration version or timestamp."""
    entries = _sorted_catalog_entries()

    if version is None:
        if observation_time is None:
            raise ValueError("Either calibration_version or observation_time must be specified.")
        dt = _parse_obstime(observation_time)
        selected_file = entries[0][2]
        for rel_time, _, fname in entries:
            if rel_time <= dt:
                selected_file = fname
            else:
                break
        return selected_file

    base_ver, sub_index = parse_calibration_version(version)
    ver_entries = [entry for entry in entries if entry[1] == base_ver]

    if response_version is not None:
        rv = response_version.strip()
        for _, _, fname in ver_entries:
            if f"_{rv}_response_table.txt" in fname:
                return fname
        prefix = "preflight" if base_ver == "preflight" else f"V{base_ver}"
        return f"aia_{prefix}_{rv}_response_table.txt"

    if not ver_entries:
        ver_entries = [
            (_parse_obstime(item["timestamp"]), _normalize_catalog_version(item["version"]), item["filename"])
            for item in DEFAULT_BUILTIN_CATALOG
            if _normalize_catalog_version(item["version"]) == base_ver
        ]

    if not ver_entries:
        raise ValueError(f"No response table entry found for calibration version '{version}'.")

    if sub_index is not None:
        if sub_index >= len(ver_entries):
            raise ValueError(
                f"Sub-version '{version}' exceeds available releases ({len(ver_entries)}) for calibration {base_ver}."
            )
        return ver_entries[sub_index][2]

    return ver_entries[-1][2]


def resolve_genx_filenames(version: int | str) -> Tuple[str, str]:
    """Map calibration version to SolarSoft GENX emissivity and instrument filenames."""
    base_ver, _ = parse_calibration_version(version)
    if base_ver == "preflight":
        return ("aia_preflight_fullemiss.genx", "aia_preflight_all_fullinst.genx")

    v = int(base_ver)
    if v in (9, 10):
        v_str = "9"
    elif v in (7, 8):
        v_str = "8"
    elif v in (5, 6):
        v_str = "6"
    elif v == 4:
        v_str = "4"
    elif v == 3:
        v_str = "3"
    elif v == 2:
        v_str = "2"
    else:
        raise ValueError(f"Unsupported calibration_version {version}. Valid versions are 1 to 10 or 'preflight'.")

    return (f"aia_V{v_str}_fullemiss.genx", f"aia_V{v_str}_all_fullinst.genx")
