# RAWS data catalogue

One tidy, consistently named folder tree of all PCR-GLOBWB and QUAlloc input
data for RAWS, plus small test domains cut out of it.

## Stable catalogue

The stable catalogue is in `/scratch/depfg/RAWS/`. Use this one for model runs, and
do not edit it by hand.

It is built from the [`main` branch of UU-Hydro/RAWS](https://github.com/UU-Hydro/RAWS/tree/main)
by `publish.sh`. Every night at 20:00, a cron job on Barry's account checks `main` and
publishes anything new.

No write access to `/scratch/depfg/RAWS/`? That's the point. Speak to Bram, Barry or Gabriel.

## Your own development catalogue

Clone the repo, create a branch, and build (needs [pixi](https://pixi.sh)):

```bash
git clone https://github.com/UU-Hydro/RAWS.git
cd RAWS/RAWS_data_catalogue
git switch -c my_change
./create_catalogue.sh
```

This creates `CATALOGUE/` in your clone, and never touches the stable catalogue:

- `GLOBAL_INPUTS/`: links to every dataset in `manifest.yml`
- `TEST_CASES/`: those datasets cropped to every basin in `testcases.yml`

To change what is in it, edit those two files as below and rerun
`./create_catalogue.sh`.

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
3. That's it. The publish job is submitted at 20:00 that night, and once it has run your
   changes are in `/scratch/depfg/RAWS/`. If it is urgent, ask Barry to run
   `sbatch publish.sh`.

`publish.sh` always builds from `main`, never from your clone. **If your pull request
is not merged, your changes will not be in the stable catalogue.**
