"""CRS and cell-zero metadata of DSS-6 Albers grids."""
import sys

import numpy as np
import pytest

from pydsstools.heclib.dss import HecDss
from pydsstools.core.gridinfo import DataType, GridInfoCreate, GridType


pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Windows-only tests")

PATHNAME = "/ALBERS/TEST/PRECIP/01JUN2021:0100/01JUN2021:0200/ALBERS/"


def test_albers_wkt_and_cell_zero(tmp_path):
    info = GridInfoCreate(
        grid_type=GridType.albers_time,
        data_type=DataType.per_cum,
        shape=(2, 3),
        cell_size=2000.0,
        lower_left_cell=(10, 20),
        coords_cell0=(500.0, 700.0),
        min_xy=(20500.0, 40700.0),
        data_units="MM",
    )
    data = np.arange(6, dtype=np.float32).reshape(2, 3)
    with HecDss.Open(str(tmp_path / "albers.dss"), version=6, mode="rw") as fid:
        fid.put_grid0(data, PATHNAME, info, normalize=False)
        stored = fid.read_grid2(PATHNAME)[1].to_dict()
        ds = fid.read_grid(PATHNAME)
        crs, result = ds.crs, ds.gridinfo
    assert "object at 0x" not in crs
    assert 'UNIT["%s"' % stored["proj_units"] in crs
    assert (stored["xcoord_cell0"], stored["ycoord_cell0"]) == (500.0, 700.0)
    assert result.coords_cell0 == (500.0, 700.0)
    assert result.lower_left_cell == (10, 20)
    assert result.min_xy == (20500.0, 40700.0)
