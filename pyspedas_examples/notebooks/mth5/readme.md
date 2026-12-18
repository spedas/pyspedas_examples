# PySPEDAS MTH5 examples

This folder contains Jupyter notebooks illustrating how to work with PySPEDAS mth5 tool.
mth5 tools allow user to load ground-based magnetic field measurements from International Federation of Digital Seismographic Networks.

| Notebook                                            | Description                                                               |
|-----------------------------------------------------|---------------------------------------------------------------------------|
| load_fdsn_example.ipynb                             | Basic example of loading and plotting data from FDSN network              |
| load_fdsn_mag_elec_example.ipynb                    | Loading and plotting magnetic and electric field from FDSN network        |
| load_fdsn_b_band_example.ipynb                      | Finding and loading B-band (10 Hz) channels with a custom request table   |
| load_fdsn_b_band_spectrum_example.ipynb             | Power spectrum and spectrogram of the B-band magnetic field               |
| explore_station_availability.ipynb                  | Instruction of how to explore availability of the stations                |
| comparison_with_published_results.ipynb             | Step-by-step guide of mth5 tool use and comparison with published results |
| miniGEM2023_load_fdsn_example.ipynb                 | Notebook presented at min-GEM 2023                                        |
| THEMIS-ARTEMIS-Post-AGU2023_load_fdsn_example.ipynb | Notebook presented at THEMIS/ARTEMIS Post AGU 2023                        |
|mth5_observations_during_storm2015.ipynb             | Example of getting mth5 data during multiple storms in 2015               |
|mth5_observations_eclipse2017.ipynb                  | Exmaple of mth5 data from ZU stations during solar eclipse in 2017        |
|mth5_observations_May2024_storm.ipynb                | Exmaple of mth5 data during May 10-13 2024 storms                         |


# Changes for PySPEDAS 2.0 and the updated mth5 tools
* `load_fdsn` is called with `datatype='mag'`. The magnetic field is stored in the tplot variable `fdsn_mag_<network>_<station>`, and `load_fdsn` returns a list of variable names, or `None` if no variable was created. The former default, `datatype='legacy'` (variable `fdsn_<network>_<station>`), is deprecated.
* `load_fdsn` can also load the electric field: `datatype='elec'` (variable `fdsn_elec_<network>_<station>`) or `datatype=['mag', 'elec']` for both fields. See `load_fdsn_mag_elec_example.ipynb`, which also needs `pip install matplotx` for the dark plot style.
* The IRIS availability web service has been retired. `explore_station_availability.ipynb` uses the EarthScope station service instead.

# Known issues
* With `mth5` 0.6.9 and `mt_metadata` 1.0.10 some stations fail to load with `1 validation error for Station` (for example 4P TNU48 and ZU LAE43). `load_fdsn(..., noexception=True)` returns `None` for them. They have been removed from the station lists in `THEMIS-ARTEMIS-Post-AGU2023_load_fdsn_example.ipynb` and `mth5_observations_May2024_storm.ipynb`.
* The same error occurs for every station of the network 1Z that was tried (CL008, CL031, CL051, CL103, CL302), for any band, including the higher sample rate bands of this network (`C`, `F`). It also occurs with `mth5` 0.6.11.
* In PyCharm, figures can be displayed above the text of a cell when the cell writes to stderr, which includes the PySPEDAS log messages. `mth5_observations_during_storm2015.ipynb` sends these messages to stdout to avoid this.


# Installation note
If you would like to execute the examples you need to install `pyspedas` and `mth5` packages. In addition, you need to have `jupyter` packed installed:
```
pip install pyspedas
pip install mth5
pip install jupyter
```

With PySPEDAS 2.0 and later, `mth5` is an optional extra, so `pip install 'pyspedas[mth5]'` installs both packages.


# Installation from git repositories
If you encounter an installation problem, you can try to install packages from git repositories, including `mt_metadata`.   

```
pip install git+https://github.com/spedas/pyspedas.git
pip install git+https://github.com/IAGA-DVI-DataStandards/mt-metadata.git
pip install git+https://github.com/IAGA-DVI-DataStandards/mth5.git
```

