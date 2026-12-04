from importlib import import_module
from pkgutil import iter_modules

import schemas
from schemas.Pose_pb2 import Pose


def test_vendored_bindings_import_and_pose_round_trips():
    bindings = [module.name for module in iter_modules(schemas.__path__) if module.name.endswith("_pb2")]
    assert len(bindings) == 23
    for name in bindings:
        import_module(f"schemas.{name}")

    pose = Pose()
    pose.lat_lon_ht.latitude_deg = 40.7551
    pose.orientation.yaw_rad = 0.3
    assert Pose.FromString(pose.SerializeToString()) == pose
