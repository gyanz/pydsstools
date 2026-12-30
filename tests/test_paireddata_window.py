"""Windowed reads of paired data."""
import sys

import numpy as np
import pytest

from pydsstools.core import PairedDataContainer
from pydsstools.heclib.dss import HecDss

PATHNAME = "/TEST/WINDOW/STAGE-FLOW///X/"
X = [10.0, 20.0, 30.0, 40.0]
Y = np.arange(1.0, 13.0).reshape(4, 3)  # rows, curves
LABELS = ["A", "B", "C"]


@pytest.fixture(params=[7, pytest.param(6, marks=pytest.mark.skipif(
    sys.platform != "win32", reason="Windows only"))])
def fid(request, tmp_path):
    pdc = PairedDataContainer(PATHNAME, Y.shape, x_data=X, y_data=Y.T.tolist(),
                              x_units="FEET", y_units="CFS", y_labels=LABELS)
    with HecDss.Open(str(tmp_path / "window.dss"), version=request.param, mode="rw") as fid:
        fid.put_pd(pdc)
        yield fid


@pytest.mark.parametrize("window", [(0, 3, 0, 2), (1, 2, 1, 1), (2, 3, 0, 2), (0, 1, 1, 2)])
def test_window(fid, window):
    r0, r1, c0, c1 = window
    df = fid.read_pd(PATHNAME, window=window)
    np.testing.assert_array_equal(df.to_numpy(), Y[r0:r1 + 1, c0:c1 + 1])
    assert df.index.tolist() == X[r0:r1 + 1]
    assert df.columns.get_level_values("labels").tolist() == LABELS[c0:c1 + 1]


def test_window_struct(fid):
    pds = fid.read_pd(PATHNAME, window=(1, 2, 1, 2), dataframe=False)
    assert pds.shape == (2, 2)
    np.testing.assert_array_equal(np.asarray(pds.y_data).T, Y[1:3, 1:3])


def test_zero_bounds_select_the_whole_axis(fid):
    # The C API uses 0 for "the whole axis".
    pds = fid._read_pd(PATHNAME, (0, 0, 2, 3))
    np.testing.assert_array_equal(pds.y_data.T, Y[:, 1:])
    pds = fid._read_pd(PATHNAME, (2, 3, 0, 0))
    np.testing.assert_array_equal(pds.y_data.T, Y[1:3])


def test_window_double_precision(fid):
    df = fid.read_pd(PATHNAME, window=(1, 2, 1, 1), value_precision="double")
    np.testing.assert_array_equal(df.to_numpy(), Y[1:3, 1:2])


def test_read_pd_labels(fid):
    assert fid.read_pd_labels(PATHNAME) == {"y0": "A", "y1": "B", "y2": "C"}
