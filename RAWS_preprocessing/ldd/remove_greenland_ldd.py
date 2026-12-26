#!/usr/bin/env python3
"""Remove Greenland from the LDDs by setting every catchment that drains to a pit on
Greenland to missing value. Whole catchments go, so the LDDs stay sound."""
import datetime
import pathlib
import shutil

import numpy as np
import pcraster as pcr
from matplotlib.path import Path
from netCDF4 import Dataset
from osgeo import gdal

gdal.UseExceptions()

S = "/scratch/depfg/sutan101/data/pcrglobwb_input_arise/develop/"
LDDS = {
    "30arcminutes": S + "global_30min_from_gmd_paper_input/routing/ldd_and_cell_area/lddsound_30min.map",
    "5arcminutes": S + "global_05min/routing/surface_water_bodies/version_20210330/lddsound_05min_version_20210330.map",
    "30arcseconds": "/archive/depfg/7006713/_chapter1/data/pcrglob_30sec_global/other/lddsound_30sec_version_202005XX_correct_lat_mv255.nc",
}
OUT = pathlib.Path("/scratch/depfg/7006713/temp/quick_commit/RAWS/RAWS_data_catalogue/preprocess/preprocessed")
MV = 255
# (lon, lat) through the sea: Davis Strait, Baffin Bay, Nares Strait, Lincoln Sea, Greenland
# Sea, Denmark Strait. Land is not used because at 30 arcmin Greenland touches Ellesmere.
GREENLAND = Path([
    (-40, 59), (-56, 60), (-57.5, 66.5), (-62, 70), (-68, 74.5), (-75, 77), (-73.8, 78.4),
    (-70, 79.6), (-69, 80.1), (-68.7, 80.3), (-67.8, 80.6), (-66.8, 80.8), (-66, 81), (-64.9, 81.1),
    (-64.3, 81.3), (-63.3, 81.6), (-62.8, 81.8), (-61.6, 82), (-60.4, 82.1), (-59, 82.6), (-55, 83.2), (-30, 84.5), (-6, 82),
    (-14, 75), (-17, 71.5), (-27, 67.2), (-33, 64),
])

for res, src in LDDS.items():
    src = pathlib.Path(src)
    ds = gdal.Open(str(src))
    west, cell, _, north, _, _ = ds.GetGeoTransform()
    codes = ds.ReadAsArray().astype(np.int32)
    rows, cols = codes.shape

    pcr.setclone(rows, cols, cell, west, north)
    ldd = pcr.numpy2pcr(pcr.Ldd, codes, MV)
    r, c = np.nonzero(codes == 5)
    inside = GREENLAND.contains_points(np.column_stack([west + (c + 0.5) * cell, north - (r + 0.5) * cell]))
    seed = np.zeros(codes.shape, np.int32)
    seed[r[inside], c[inside]] = 1
    drop = pcr.pcr2numpy(pcr.catchment(ldd, pcr.numpy2pcr(pcr.Boolean, seed, 0)), 0) == 1
    codes[drop] = MV

    dst = OUT / res / f"{src.stem}_no_greenland{src.suffix}"
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix == ".map":
        pcr.report(pcr.numpy2pcr(pcr.Ldd, codes, MV), str(dst))
    else:
        shutil.copy(src, dst)
        with Dataset(dst, "a") as nc:
            nc["Band1"][:] = codes
            nc.history = f"{datetime.date.today()}: Greenland catchments set to {MV} by remove_greenland_ldd.py\n" + nc.history
    print(f"{res}: removed {drop.sum()} cells, wrote {dst}")
