"""Units and type words stored by put_ts(..., location=...) in DSS-6 files."""
import sys

import numpy as np
import pytest

from pydsstools.heclib.dss import HecDss
from pydsstools.core.location import LocationInfo

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Windows-only tests")


@pytest.mark.parametrize(
    "pathname, kwargs",
    [
        ("/TEST/REG/FLOW//1HOUR/LOC/", {"start_time": "01JAN2021 0100"}),
        ("/TEST/IRR/FLOW//IR-MONTH/LOC/", {"times": ["02JAN2021 0600", "05JAN2021 1330", "20JAN2021 0000"]}),
    ],
)
def test_units_and_type_are_blank_padded(tmp_path, pathname, kwargs):
    path = tmp_path / "loc6.dss"
    location = LocationInfo(pathname, x=-81.25, y=28.5, z=12.75, time_zone="UTC")
    with HecDss.Open(str(path), version=6, mode="rw") as fid:
        fid.put_ts(pathname, values=[1.0, 2.0, 3.0], data_units="CFS", data_type="PER-AV",
                   location=location, **kwargs)
        ts, loc = fid.read_ts(pathname, location=True)
        assert (ts.data_units, ts.data_type) == ("CFS", "PER-AV")
        assert list(ts.values[:3]) == [1.0, 2.0, 3.0]
        assert (loc.x, loc.y, loc.z, loc.time_zone) == (-81.25, 28.5, 12.75, "UTC")
    # The internal header holds units and type as 8-character blank-padded words.
    assert b"CFS     PER-AV  " in path.read_bytes()


@pytest.mark.parametrize("supplemental", [{}, {"key": "value"}])
def test_empty_time_zone_and_supplemental(tmp_path, supplemental):
    pathname = "/TEST/REG/FLOW//1HOUR/LOC/"
    location = LocationInfo(pathname, x=-81.25, y=28.5, z=12.75, supplemental=supplemental)
    with HecDss.Open(str(tmp_path / "loc6.dss"), version=6, mode="rw") as fid:
        fid.put_ts(pathname, values=[1.0, 2.0, 3.0], start_time="01JAN2021 0100",
                   data_units="CFS", data_type="PER-AV", location=location)
        _, loc = fid.read_ts(pathname, location=True)
    assert (loc.time_zone or "").strip() == ""
    assert loc.supplemental == supplemental
