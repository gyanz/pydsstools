"""DSS-6 specified grids whose optional header strings are empty."""
import sys

import numpy as np
import pytest

from pydsstools.heclib.dss import HecDss
from pydsstools.core.gridinfo import DataType, GridInfoCreate, GridType
from pydsstools.core.gridinfo.v6 import conversion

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

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Windows-only tests")


@pytest.mark.parametrize(
    "kwargs, crs_name",
    [
        ({}, "UTM17N"),  # GridInfoCreate leaves tzid empty
        ({"crs": "", "crs_name": ""}, ""),
        ({"crs": "", "crs_name": "UTM17N"}, "UTM17N"),
    ],
)
def test_specified_grid_with_empty_strings(tmp_path, kwargs, crs_name):
    with HecDss.Open(str(tmp_path / "spec.dss"), version=6, mode="rw") as fid:
        fid.put_grid0(DATA, PATHNAME, specified_info(**kwargs))
        ds = fid.read_grid(PATHNAME)
        info = ds.gridinfo
    assert info.tzid == ""
    assert info.crs_name == crs_name


def test_specified_grid_with_zero_length_strings(tmp_path, monkeypatch):
    # put_grid0 stores an empty string as one blank word; other programs may store none.
    str_to_ints = conversion.str_to_ints
    monkeypatch.setattr(conversion, "str_to_ints", lambda s: str_to_ints(s) if s else [])
    with HecDss.Open(str(tmp_path / "spec.dss"), version=6, mode="rw") as fid:
        fid.put_grid0(DATA, PATHNAME, specified_info(crs="", crs_name="", tzid=""))
        data, info6 = fid.read_grid2(PATHNAME)
        info = fid.read_grid(PATHNAME).gridinfo
    assert (info6.crs_name_length, info6.crs_def_length, info6.tzid_length) == (0, 0, 0)
    assert info6.nodata == -9999.0
    assert data.tolist() == [4.0, None, 6.0, 1.0, 2.0, 3.0]
    assert (info.crs_name, info.tzid) == ("", "")
