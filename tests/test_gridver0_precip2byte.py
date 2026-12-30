"""Round trip of PRECIP_2_BYTE grids, including cells that round outside the stored min and max."""
import sys

import numpy as np
import pytest

from pydsstools.heclib.dss import HecDss
from pydsstools.core.enums import CompressionMethod
from pydsstools.core.gridinfo import DataType, GridInfoCreate, GridType


pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Windows-only tests")

PATHNAME = "/HRAP/TEST/PRECIP/01JUN2021:0100/01JUN2021:0200/P2B/"


def test_precip2byte_round_trip(tmp_path):
    # With a factor of 100, 0.003 is stored as 0 (below min) and 49.796 as 49.80 (above max).
    data = np.array([[0.003, 0.003, 1.23], [2.0, np.nan, 49.796]], np.float32)
    info = GridInfoCreate(
        grid_type=GridType.hrap_time,
        data_type=DataType.per_cum,
        shape=data.shape,
        cell_size=4762.5,
        min_xy=(0.0, 0.0),
        data_units="MM",
        compression_method=CompressionMethod.hec,
        compression_base=0.0,
        compression_factor=100.0,
    )
    with HecDss.Open(str(tmp_path / "p2b.dss"), version=6, mode="rw") as fid:
        fid.put_grid0(data, PATHNAME, info, flipud=False)
        flat, info6 = fid.read_grid2(PATHNAME)
        grid = fid.read_grid(PATHNAME).read()
    assert info6.compression_method == 101001
    expected = np.array([[0.0, 0.0, 1.23], [2.0, np.nan, 49.80]])
    for result in (flat, grid):
        values = np.ma.filled(np.ma.asarray(result, dtype=float), np.nan).reshape(2, 3)
        if result is grid:
            values = values[::-1]
        np.testing.assert_allclose(values, expected, atol=1e-4)
