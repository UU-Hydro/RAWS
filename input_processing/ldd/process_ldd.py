from pathlib import Path

import geopandas as gpd
import numpy as np
from netCDF4 import Dataset
from osgeo import gdal
from shapely import Polygon

gdal.UseExceptions()

out = Path(__file__).resolve().parents[3] / "preprocess_output/ldd"
out.mkdir(parents=True, exist_ok=True)
mv = 255


ldds = {
    "30arcminutes": "/scratch/depfg/sutan101/data/pcrglobwb_input_arise/develop/global_30min_from_gmd_paper_input/routing/ldd_and_cell_area/lddsound_30min.map",
    "5arcminutes": "/scratch/depfg/sutan101/data/pcrglobwb_input_arise/develop/global_05min/routing/surface_water_bodies/version_20210330/lddsound_05min_version_20210330.map",
    "30arcseconds": "/archive/depfg/7006713/_chapter1/data/pcrglob_30sec_global/other/lddsound_30sec_version_202005XX_correct_lat_mv255.nc",
}
water_bodies = {
    "30arcminutes": "/scratch/depfg/sutan101/data/pcrglobwb_input_arise/develop/global_30min_from_gmd_paper_input/routing/surface_water_bodies/waterBodies30min.nc",
    "5arcminutes": "/scratch/depfg/sutan101/data/pcrglobwb_input_arise/develop/global_05min/routing/surface_water_bodies/version_20210330/lakes_and_reservoirs_05min_global_version_20210330.nc",
    "30arcseconds": "/scratch/depfg/sutan101/data/pcrglobwb_input_arise/develop/global_30sec/routing/surface_water_bodies/version_2020-05-XX/lakes_and_reservoirs_30sec_global_2019_version_202005XX.nc",
}
pit = 5
# row and column step to the downstream cell per LDD code, rows run north to south
row_step = np.array([0, 1, 1, 1, 0, 0, 0, -1, -1, -1])
col_step = np.array([0, -1, 0, 1, -1, 0, 1, -1, 0, 1])
greenland_geojson = {
    "type": "Feature",
    "properties": {},
    "geometry": {
        "type": "LineString",
        "coordinates": [
            [-40, 59], [-56, 60], [-57.5, 66.5], [-62, 70], [-68, 74.5], [-75, 77], [-73.8, 78.4],
            [-70, 79.6], [-69, 80.1], [-68.7, 80.3], [-67.8, 80.6], [-66.8, 80.8], [-66, 81], [-64.9, 81.1],
            [-64.3, 81.3], [-63.3, 81.6], [-62.8, 81.8], [-61.6, 82], [-60.4, 82.1], [-59, 82.6], [-55, 83.2],
            [-30, 84.5], [-6, 82], [-14, 75], [-17, 71.5], [-27, 67.2], [-33, 64], [-40, 59]
        ]
    }
}
greenland_line = gpd.GeoDataFrame.from_features([greenland_geojson], crs="EPSG:4326").geometry.iloc[0]
greenland = Polygon(greenland_line.coords)  # closes the line if its ends do not meet

caspian_id = 10001  # waterBodyIds value of the Caspian Sea, the same at every resolution and in every year
caspian_bounds = (45, 35, 56, 49)  # left, bottom, right, top, with land on every side of the sea

def read_ldd(source):
    """Return the LDD in source with the latitude and longitude of its cell centres."""
    ds = gdal.Open(source)
    west, cell, _, north, _, _ = ds.GetGeoTransform()
    ldd_array = ds.ReadAsArray()
    rows, cols = ldd_array.shape
    lat = north - (np.arange(rows) + 0.5) * cell
    lon = west + (np.arange(cols) + 0.5) * cell
    return ldd_array, lat, lon


def remove_greenland(ldd_array, lat, lon):
    """Return ldd_array with the cells inside the Greenland outline set to mv."""
    # only test land cells in the outline's bounding box, the 30 arcsec grid has 933 million cells
    left, bottom, right, top = greenland.bounds
    in_box = (lat[:, None] > bottom) & (lat[:, None] < top) & (lon > left) & (lon < right)
    r, c = np.nonzero(in_box & (ldd_array != mv))
    inside = gpd.GeoSeries.from_xy(lon[c], lat[r], crs="EPSG:4326").within(greenland).to_numpy()
    ldd_array[r[inside], c[inside]] = mv
    return ldd_array


def remove_caspian(ldd_array, lat, lon, water_body_source):
    """Return ldd_array with the Caspian Sea set to mv and the rivers that reach it ending in a pit."""
    with Dataset(water_body_source) as nc:
        caspian = np.ma.filled(nc["waterBodyIds"][0], 0) == caspian_id

    # only test land cells in a box around the sea, the 30 arcsec grid has 933 million cells
    left, bottom, right, top = caspian_bounds
    in_box = (lat[:, None] > bottom) & (lat[:, None] < top) & (lon > left) & (lon < right)
    r, c = np.nonzero(in_box & (ldd_array != mv))
    inside = caspian[r, c]
    ldd_array[r[inside], c[inside]] = mv

    # end the rivers that drain into the sea in a pit
    r, c = r[~inside], c[~inside]
    code = ldd_array[r, c]
    mouth = caspian[r + row_step[code], c + col_step[code]]
    ldd_array[r[mouth], c[mouth]] = pit
    return ldd_array


for resolution, source in ldds.items():
    ldd_array, lat, lon = read_ldd(source)
    ldd_array = remove_greenland(ldd_array, lat, lon)
    ldd_array = remove_caspian(ldd_array, lat, lon, water_bodies[resolution])

    save_path = out / f"lddsound_{resolution}_RAWS_2027.nc"
    with Dataset(save_path, "w", format="NETCDF4_CLASSIC") as nc:
        nc.setncatts({
            "Conventions": "CF-1.5",
            "title": f"Local drain direction; excluding Greenland and the Caspian Sea, {resolution}",
            "source": source,
        })
        nc.createDimension("lat", lat.size)
        nc.createDimension("lon", lon.size)

        lat_var = nc.createVariable("lat", "f8", ("lat",))
        lat_var.setncatts({"standard_name": "latitude", "long_name": "latitude", "units": "degrees_north"})
        lat_var[:] = lat

        lon_var = nc.createVariable("lon", "f8", ("lon",))
        lon_var.setncatts({"standard_name": "longitude", "long_name": "longitude", "units": "degrees_east"})
        lon_var[:] = lon

        # the model takes the one variable that is not lat/lon
        ldd_var = nc.createVariable("Band1", "i2", ("lat", "lon"), zlib=True, complevel=1, fill_value=mv)
        ldd_var.setncatts({"long_name": "local drain direction", "missing_value": np.int16(mv)})
        ldd_var[:] = ldd_array
    print(f"{resolution}: wrote {save_path}")
