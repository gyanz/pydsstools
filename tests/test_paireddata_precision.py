"""value_precision of read_pd.

paired_double6.dss and paired_double7.dss hold one double-precision record (type 205).
They were written with ras-commander-fast-dss because put_pd stores floats only.
"""
import gc
import shutil
import sys
from pathlib import Path

import numpy as np
import pytest

from pydsstools.heclib.dss import HecDss

DATA = Path(__file__).parent / "data"
PATHNAME = "/TEST/DOUBLE/STAGE-FLOW///PDD/"
X = np.array([1.1, 2.2, 3.3])
Y = np.array([[16777217.0, 0.1], [1.123456789012, 0.2], [3.0, 0.3]])


@pytest.fixture(params=[7, pytest.param(6, marks=pytest.mark.skipif(
    sys.platform != "win32", reason="Windows only"))])
def fid(request, tmp_path):
    name = f"paired_double{request.param}.dss"
    shutil.copy(DATA / name, tmp_path / name)
    with HecDss.Open(str(tmp_path / name), mode="r") as fid:
        yield fid


@pytest.mark.parametrize("precision", ["double", "native"])
def test_double_record_keeps_precision(fid, precision):
    df = fid.read_pd(PATHNAME, value_precision=precision)
    assert (df.dtypes == np.float64).all()
    np.testing.assert_array_equal(df.to_numpy(), Y)
    np.testing.assert_array_equal(df.index.to_numpy(), X)


def test_default_is_float(fid):
    df = fid.read_pd(PATHNAME)
    assert (df.dtypes == np.float32).all()
    np.testing.assert_array_equal(df.to_numpy(), Y.astype(np.float32))


def test_get_data(fid):
    x, y, labels = fid.read_pd(PATHNAME, dataframe=False, value_precision="double").get_data()
    np.testing.assert_array_equal(x, [X])
    np.testing.assert_array_equal(y, Y.T)
    assert labels == ["", ""]


@pytest.mark.parametrize("precision", ["float", "double"])
def test_arrays_keep_the_record_alive(fid, precision):
    # The PairedDataStruct is a temporary; its buffers must outlive it.
    arrays = [fid.read_pd(PATHNAME, dataframe=False, value_precision=precision).y_data
              for _ in range(200)]
    gc.collect()
    expected = Y.T.astype(arrays[0].dtype)
    for values in arrays:
        np.testing.assert_array_equal(values, expected)


def test_float_record():
    with HecDss.Open(str(DATA / "sampleA.dss"), mode="r") as fid:
        path = "/PAIREDDATA/COWLITZ/FREQ-FLOW////"
        single = fid.read_pd(path)
        native = fid.read_pd(path, value_precision="native")
        double = fid.read_pd(path, value_precision="double")
    assert (native.dtypes == np.float32).all()
    assert (double.dtypes == np.float64).all()
    np.testing.assert_array_equal(native.to_numpy(), single.to_numpy())
    np.testing.assert_array_equal(double.to_numpy(), single.to_numpy())


def test_invalid_precision(fid):
    with pytest.raises(ValueError):
        fid.read_pd(PATHNAME, value_precision="quad")
