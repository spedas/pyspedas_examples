"""Read-only configuration and cache checks for the PyHC 2027 notebooks.

No mission loaders are called: these checks do not contact data servers, download
files, save preferences, or change live CONFIG dictionaries. File presence is a
prerequisite, not a check of scientific quality or continuous time coverage.
"""

from copy import deepcopy
import importlib
from importlib.metadata import version
import os
from pathlib import Path
import re


PREPARATION_NOTEBOOK = "00_Prepare_PySPEDAS.ipynb"


class TutorialSetupError(RuntimeError):
    """The selected tutorial needs preparation or a fresh kernel."""


def _state(probes, dates):
    return [f"th{p}/l1/state/{d[:4]}/th{p}_l1_state_{d}{{state_suffix}}"
            for p in probes for d in dates]


def _themis(product, probes, date):
    return [f"th{p}/l2/{product}/{date[:4]}/th{p}_l2_{product}_{date}_v*.cdf"
            for p in probes]


def _ground(sites, date, variometers=False):
    files = ["thg/gmags_meta.csv"]
    for site in sites:
        branch = ("greenland_gmag/l2" if site == "hov" else
                  "l2/variometers" if variometers else "l2/mag")
        files.append(f"thg/{branch}/{site}/{date[:4]}/thg_l2_mag_{site}_{date}_v*.cdf")
    return files


def _orbit(dates):
    return [f"orb/def/{d[:4]}/erg_orb_l2_{d}_v*.cdf" for d in dates]


def _mgf(dates, datatype="8sec", coord=None):
    return [f"mgf/l2/{datatype}/{d[:4]}/{d[4:6]}/erg_mgf_l2_{datatype}"
            f"{'_' + coord if coord else ''}_{d}_v*.cdf" for d in dates]


def _mec(probes, dates):
    return [f"mms{p}/mec/srvy/l2/epht89q/{d[:4]}/{d[4:6]}/"
            f"mms{p}_mec_srvy_l2_epht89q_{d}_v*.cdf" for p in probes for d in dates]


BURST_TIMES = ["20240511143943", "20240511144203", "20240511144413", "20240511144633"]


def _burst(instrument, datatype="", times=BURST_TIMES):
    return [f"mms2/{instrument}/brst/l2/{datatype + '/' if datatype else ''}2024/05/"
            f"mms2_{instrument}_brst_l2_{datatype + '_' if datatype else ''}{t}_v*.cdf"
            for t in times]


OMNI_2023 = ["hro_1min/2023/omni_hro_1min_20230301_v*.cdf"]
OMNI_2024 = ["hro_1min/2024/omni_hro_1min_20240501_v*.cdf"]
GOES_FIELD = ["goes18/l2/data/magn-l2-hires/2024/05/dn_magn-l2-hires_g18_d20240510_v*.nc"]
GOES_ORBIT = ["goes18/orbit/2024/goes18_ephemeris_ssc_20240101_v*.cdf"]
MMS1_FIELD = ["mms1/fgm/srvy/l2/2024/05/mms1_fgm_srvy_l2_20240510_v*.cdf"]

# ERG entries use JAXA/ERG-SC paths; required_files translates SPDF layouts.
# The state suffix is selected from the saved THEMIS layout, not a provider name.
_REQUIREMENTS = {
    "01": {
        "themis": (_state("ab", ["20230324"]) + _themis("fgm", "a", "20230324")
                   + _themis("esa", "a", "20230324")
                   + _ground(["fsmi", "fykn", "atha"], "20230324")
                   + ["slp/l1/eph/2023/slp_l1_eph_20230324_v*.cdf"]),
        "erg": _orbit(["20230324"]), "omni": OMNI_2023,
    },
    "02": {"themis": _state("a", ["20230324"]) + _themis("fgm", "a", "20230324")},
    "03": {
        "themis": _state("abcde", ["20240510", "20240511", "20240512"]),
        "erg": _orbit(["20240510", "20240511", "20240512"]),
        "omni": OMNI_2024, "goes": GOES_ORBIT,
        "mms": _mec("2", ["20240510", "20240511", "20240512"]),
        "noaa": ["Kp_def2024.wdc"],
        "kyoto": ["dst_*/202405/index.html"],
    },
    "04": {
        "themis": (_state("a", ["20230324", "20070323"]) + _themis("fgm", "a", "20230324")),
        "omni": OMNI_2023, "noaa": ["Kp_def2023.wdc"],
        "kyoto": ["dst_*/202303/index.html"],
    },
    "05": {
        "erg": (_mgf(["20240511", "20240512"]) + _orbit(["20240511", "20240512"])
                + _mgf(["2024051123", "2024051200"], "256hz", "dsi")
                + [f"pwe/hfa/l3/2024/05/erg_pwe_hfa_l3_1min_{d}_v*.cdf"
                   for d in ["20240511", "20240512"]]),
    },
    "06": {"erg": _mgf(["2024051123"], "256hz", "gse")},
    "07": {
        "themis": (_state("bc", ["20240510"]) + _themis("fgm", "bc", "20240510")
                   + _ground(["ded", "brw", "fykn", "eagl", "cmo", "gako"], "20240510")),
        "mms": MMS1_FIELD + _mec("1", ["20240510"]),
        "goes": GOES_FIELD, "omni": OMNI_2024,
    },
    "08": {
        "themis": (_state("ad", ["20260119"]) + _themis("fit", "ad", "20260119")
                   + _ground(["kevo", "cola"], "20260119", variometers=True)),
    },
    "09": {
        "themis": (_state("c", ["20240510"]) + _themis("fgm", "c", "20240510")
                   + _themis("mom", "c", "20240510")),
    },
    "10": {
        "mms": (_burst("fgm") + _burst("fpi", "dis-moms") + _burst("fpi", "des-moms")
                + _burst("edp", "dce") + _burst("hpca", "moments")
                + _burst("fpi", "dis-dist")
                + _burst("fpi", "des-dist", BURST_TIMES[1:3])
                + _burst("edp", "scpot", BURST_TIMES[1:3])
                + _mec("1234", ["20240511"])
                + [f"ancillary/mms/tetrahedron_qf/MMS_DEFQ_{d}.V*"
                   for d in ["2024131_2024132", "2024132_2024133", "2024133_2024134"]]),
    },
    "11": {
        "themis": (_state("a", ["20240510"]) + _themis("fgm", "ab", "20240510")
                   + _themis("esa", "a", "20240510") + _themis("mom", "b", "20240510")
                   + _ground(["gill", "hov", "gako", "radi"], "20240510")),
    },
}


def _notebook_key(notebook):
    key = Path(notebook).name.split("_", 1)[0]
    if key not in _REQUIREMENTS:
        raise ValueError(f"No prerequisite manifest for {notebook!r}")
    return key


def _erg_spdf_path(pattern):
    pattern = re.sub(r"/(\d{4})/\d{2}/", r"/\1/", pattern)
    if pattern.startswith("orb/def/"):
        pattern = pattern.replace("orb/def/", "orb/l2/def/", 1)
    elif pattern.startswith("mgf/l2/256hz/"):
        coord = re.search(r"erg_mgf_l2_256hz_(\w+)_\d", pattern).group(1)
        pattern = pattern.replace("mgf/l2/256hz/", f"mgf/l2/256hz_{coord}/", 1)
    elif pattern.startswith("pwe/hfa/l3/"):
        pattern = pattern.replace("pwe/hfa/l3/", "pwe/hfa/l3/1min/", 1)
    return pattern


def required_files(mission, config, notebook=None):
    """Return this lesson's file patterns, or the course union, for a live layout."""
    lessons = [_REQUIREMENTS[_notebook_key(notebook)]] if notebook else _REQUIREMENTS.values()
    patterns = sorted({p for lesson in lessons for p in lesson.get(mission, [])})
    if mission == "themis":
        layout = config.get("remote_data_layout")
        if layout not in {"themis", "spdf"}:
            raise ValueError(f"Unsupported THEMIS layout {layout!r}")
        suffix = "_v*.cdf" if layout == "spdf" else ".cdf"
        patterns = [p.replace("{state_suffix}", suffix) for p in patterns]
    elif mission == "erg":
        layout = config.get("satellite_remote_data_layout")
        if layout not in {"ergsc", "spdf"}:
            raise ValueError(f"Unsupported ERG science layout {layout!r}")
        if layout == "spdf":
            patterns = [_erg_spdf_path(p) for p in patterns]
    return patterns


def setting_matches(key, expected, actual):
    """Compare local directories by location, allowing a trailing separator."""
    if key in {"local_data_dir", "plot_directory"} and isinstance(expected, str) and isinstance(actual, str):
        return Path(expected).expanduser().resolve() == Path(actual).expanduser().resolve()
    return expected == actual


def _check_preferences(label, saved, effective, required_keys, problems):
    for key in required_keys:
        if key not in saved:
            problems.append(f"{label}: preparation has not saved {key}.")
    for key, value in saved.items():
        if key in effective and not setting_matches(key, value, effective[key]):
            problems.append(f"{label}.{key}: this kernel differs from saved preferences; restart it or check environment overrides.")


def check_setup(notebook):
    """Fail early with recovery instructions; leave all preferences and CONFIGs alone."""
    key = _notebook_key(notebook)
    problems = []
    try:
        preferences = importlib.import_module("pyspedas.preferences")
        saved = preferences.reload_preferences()
        plotting = importlib.import_module("pyspedas.config").CONFIG["plotting"]
        modules = {m: importlib.import_module(f"pyspedas.projects.{m}.config")
                   for m in _REQUIREMENTS[key]}
    except (ImportError, AttributeError, ValueError, TypeError, OSError) as error:
        raise TutorialSetupError(
            f"Cannot read the tutorial configuration: {error}\n"
            f"Run {PREPARATION_NOTEBOOK} in the shared class environment, then restart this kernel."
        ) from error

    _check_preferences("plotting", saved.get("pyspedas", {}).get("plotting", {}),
                       plotting, ["plot_directory", "global_display"], problems)
    plot_root = Path(plotting["plot_directory"]).expanduser()
    if not plot_root.is_absolute() or not plot_root.is_dir() or not os.access(plot_root, os.W_OK):
        problems.append("Plot output needs an existing, writable absolute directory; rerun the plot section in preparation.")

    checked = {}
    for mission, module in modules.items():
        config = module.CONFIG
        required_keys = ["local_data_dir"]
        if "no_download" in config:
            required_keys.append("no_download")
        if mission == "themis":
            required_keys += ["remote_data_dir", "remote_data_layout"]
        elif mission == "erg":
            required_keys += ["satellite_remote_data_dir", "satellite_remote_data_layout",
                              "att_remote_data_dir", "att_remote_data_layout"]
        elif mission == "mms":
            required_keys += ["data_access", "remote_data_dir" if config.get("data_access") == "archive" else "sdc_data_dir"]
        _check_preferences(mission, saved.get("projects", {}).get(mission, {}),
                           config, required_keys, problems)
        root = Path(config["local_data_dir"]).expanduser()
        if not root.is_absolute():
            problems.append(f"{mission}: save an absolute local_data_dir in preparation.")
        try:
            patterns = required_files(mission, config, notebook)
        except ValueError as error:
            problems.append(str(error))
            continue
        missing = [p for p in patterns if not any(f.is_file() and f.stat().st_size > 0 for f in root.glob(p))]
        if missing:
            problems.append(f"{mission}: {len(missing)} required files missing or empty under {root}.")
            problems.extend(f"  {p}" for p in missing[:8])
            if len(missing) > 8:
                problems.append(f"  ... and {len(missing) - 8} more.")
        checked[mission] = len(patterns)

    if problems:
        raise TutorialSetupError(
            "Tutorial preparation needs attention:\n" + "\n".join(problems)
            + f"\nRun {PREPARATION_NOTEBOOK}, download/unpack this lesson's caches, "
              "then restart this notebook's kernel and run from the top. "
              "Change providers and preferences in preparation."
        )
    print(f"PySPEDAS {version('pyspedas')}: saved configuration and {sum(checked.values())} local-file checks passed.")
    print("Plot output:", plot_root)
    if key == "01":
        print("The optional HAPI example still needs its live server; it does not use the mission cache.")
    return deepcopy(checked)
