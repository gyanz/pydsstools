"""DSS-6 specified grids whose header is longer or shorter than the default read buffer."""
import sys

import numpy as np
import pytest

from pydsstools.heclib.dss import HecDss
from pydsstools.core.gridinfo import DataType, GridInfoCreate, GridType
from pydsstools.core.gridinfo.v6.structures import GridInfo6Base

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


def long_wkt(extra):
    return WKT[:-1] + ',EXTENSION["PAD","' + "x" * extra + '"]]'


@pytest.mark.parametrize("extra", [0, 800, 3000, 20000])
def test_read_grid2_long_crs_definition(tmp_path, extra):
    wkt = long_wkt(extra)
    with HecDss.Open(str(tmp_path / "spec.dss"), version=6, mode="rw") as fid:
        fid.put_grid0(DATA, PATHNAME, specified_info(crs=wkt, tzid="UTC"))
        for _ in range(5):
            data, info = fid.read_grid2(PATHNAME)
            grid = fid.read_grid(PATHNAME)
            info = info.to_dict()
            assert info["crs_def"] == wkt
            assert info["tzid"] == "UTC"
            assert info["nodata"] == -9999.0
            assert data.tolist() == [4.0, None, 6.0, 1.0, 2.0, 3.0]
            assert grid.gridinfo.shape == DATA.shape


def test_truncated_header_is_rejected(tmp_path, monkeypatch):
    to_int_array = GridInfo6Base.to_int_array
    with HecDss.Open(str(tmp_path / "spec.dss"), version=6, mode="rw") as fid:
        with monkeypatch.context() as patch:
            patch.setattr(GridInfo6Base, "to_int_array", lambda self: to_int_array(self)[:40])
            fid.put_grid0(DATA, PATHNAME, specified_info())
        assert fid.read_grid2(PATHNAME) is None
