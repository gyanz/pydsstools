"""Flat size stored in the header of DSS-6 grids."""
import numpy as np
import pytest

from pydsstools.core.gridinfo import DataType, GridInfoCreate, GridType
from pydsstools.core.gridinfo.v6 import gridinfo7_to_gridinfo6
from pydsstools.core.gridinfo.v6.structures import GridInfo6

WKT = (
    'PROJCS["WGS_1984_UTM_Zone_17N",GEOGCS["GCS_WGS_1984",DATUM["D_WGS_1984",'
    'SPHEROID["WGS_1984",6378137.0,298.257223563]],PRIMEM["Greenwich",0.0],'
    'UNIT["Degree",0.0174532925199433]],PROJECTION["Transverse_Mercator"],'
    'PARAMETER["False_Easting",500000.0],PARAMETER["False_Northing",0.0],'
    'PARAMETER["Central_Meridian",-81.0],PARAMETER["Scale_Factor",0.9996],'
    'PARAMETER["Latitude_Of_Origin",0.0],UNIT["Meter",1.0]]'
)
PATHNAME = "/UTM17N/TEST/PRECIP/01JUN2021:0100/01JUN2021:0200/SPEC/"
DATA = np.array([[1.0, 2.0, 3.0], [4.0, -9999.0, 6.0]], np.float32)


def specified_info(**kwargs):
    args = dict(
        grid_type=GridType.specified_time,
        data_type=DataType.per_cum,
        shape=DATA.shape,
        cell_size=1000.0,
        crs=WKT,
        crs_name="UTM17N",
        nodata=-9999.0,
        min_xy=(250000.0, 4400000.0),
        data_units="MM",
    )
    args.update(kwargs)
    return GridInfoCreate(**args)


@pytest.mark.parametrize("tzid", ["", "UTC", "America/New_York"])
@pytest.mark.parametrize("crs", ["", WKT, WKT + "  "])
def test_specified_flat_size_matches_serialized_header(crs, tzid):
    info6 = gridinfo7_to_gridinfo6(specified_info(crs=crs, tzid=tzid), PATHNAME)
    header = info6.to_int_array()
    assert header[0] == info6.info_fsize == 4 * header.size


@pytest.mark.parametrize("grid_type", [GridType.hrap_time, GridType.albers_time])
def test_other_flat_sizes_match_serialized_header(grid_type):
    info7 = GridInfoCreate(
        grid_type=grid_type, data_type=DataType.per_cum, shape=(2, 3), cell_size=2000.0,
        min_xy=(0.0, 0.0), data_units="MM",
    )
    header = gridinfo7_to_gridinfo6(info7, PATHNAME).to_int_array()
    assert header[0] == 4 * header.size


@pytest.mark.parametrize("info6", [
    GridInfo6.get_specinfo6(50, 200, 50),
    *(GridInfo6.from_grid_type(code) for code in (400, 410, 420, 430)),
])
def test_new_grid_info_flat_size(info6):
    assert info6.info_fsize == 4 * info6.to_int_array().size
