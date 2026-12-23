# RAWS data catalogue

One tidy, consistently named folder tree of all PCR-GLOBWB and QUAlloc input
data for RAWS, plus small test domains cut out of it.

## Stable catalogue

The stable catalogue is in `/scratch/depfg/RAWS/`. This contains the most up to date cataloge and is what the runners in the [UU-Hydro/PCR-GLOBWB_model/RAWS](https://github.com/UU-Hydro/PCR-GLOBWB_model/tree/RAWS) uses by defualt.

Its built from the `main` branch in this repo and kept up to hourly. A cron job on Barry's account checks `main`
and runs `pixi run publish-if-new`, which submits a publish job if anything is new.

## Your own development catalogue

Clone the repo, create a branch, and build (needs [pixi](https://pixi.sh)):

```bash
git clone https://github.com/UU-Hydro/RAWS.git
cd RAWS/RAWS_data_catalogue
git switch -c my_change
pixi run create
```

This creates `CATALOGUE/` in your clone, and never touches the stable catalogue:

- `GLOBAL_INPUTS/`: links to every dataset in `manifest.yml`
- `TEST_CASES/`: those datasets cropped to every basin in `testcases.yml`

To change what is in it, edit those two files as below and rerun
`pixi run create`.

### Add a dataset

Add an entry to `manifest.yml`. The nesting sets the folder it goes in:

```yaml
5arcminutes:
  routing:
    cell_area:
      src: /scratch/.../cdo_gridarea_clone_global_05min_correct_lats.nc
      dst: cell_area.nc
      ini_key: cellAreaMap
```

- `src`: the file or directory where the data really lives
- `dst`: its name in the catalogue
- `ini_key`: the PCR-GLOBWB or QUAlloc ini option(s) it feeds

### Add a test case

Add an entry to `testcases.yml`:

```yaml
tugela:
  outlets: [[31.4583, -29.2083]]
  search: [26.0, 34.0, -33.0, -25.0]
```

- `outlets`: `[lon, lat]` of each river mouth, approximate is fine
- `search`: `[west, east, south, north]` window that contains the whole basin
  (optional, default 5 degrees around the outlets)
- `sub_basins`: maximum number of sub-basins to split it into (optional)

The comments in `testcases.yml` explain these in full.

## Getting your changes into the stable catalogue

1. Open a pull request to `main` on [UU-Hydro/RAWS](https://github.com/UU-Hydro/RAWS).
2. Wait until it is accepted and **merged**.
3. Once merged, the stable catalogue is updated on the hour if `main` contains updated. If it is urgent, ask Barry to run
   `pixi run publish`.

`pixi run publish` always builds from `main`, never from your clone. **If your pull request
is not merged, your changes will not be in the stable catalogue.**
