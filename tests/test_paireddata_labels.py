"""Curve labels written with put_pd."""
import sys

import numpy as np
import pytest

from pydsstools.core import PairedDataContainer
from pydsstools.heclib.dss import HecDss

# DSS-6 files can only be created on Windows.
WINDOWS = sys.platform == "win32"

PATHNAME = "/TEST/LABELS/STAGE-FLOW///WRITE/"


@pytest.mark.parametrize("version", [7, pytest.param(6, marks=pytest.mark.skipif(not WINDOWS, reason="Windows only"))])
def test_put_pd_curve_labels_round_trip(tmp_path, version):
    pdc = PairedDataContainer(
        PATHNAME,
        (3, 2),
        x_data=[1.0, 2.0, 3.0],
        y_data=[[10.0, 20.0, 30.0], [40.0, 50.0, 60.0]],
        x_units="FEET",
        y_units="CFS",
        y_labels=["EXISTING", "PROPOSED"],
    )
    with HecDss.Open(str(tmp_path / "labels.dss"), version=version, mode="rw") as fid:
        fid.put_pd(pdc)
        df = fid.read_pd(PATHNAME, dataframe=True)
    assert df.columns.get_level_values("labels").tolist() == ["EXISTING", "PROPOSED"]
    np.testing.assert_array_equal(df.to_numpy(), [[10, 40], [20, 50], [30, 60]])


def test_preallocate_pd_with_labels(tmp_path):
    with HecDss.Open(str(tmp_path / "prealloc.dss"), version=7, mode="rw") as fid:
        fid.preallocate_pd(PATHNAME, (3, 2), x_data=[1.0, 2.0, 3.0], y_labels=["A", "B"])
        info = fid.pd_info(PATHNAME)
        labels = fid.read_pd_labels(PATHNAME)
    assert (info["curve_no"], info["data_no"]) == (2, 3)
    assert labels == {"y0": "A", "y1": "B"}
