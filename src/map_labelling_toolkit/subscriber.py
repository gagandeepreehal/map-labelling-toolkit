import json
import sys
import time
from pathlib import Path


def capture_trace(trace_path, topic="rec_gnss"):
    try:
        from ecal.core import core as ecal_core
        from ecal.core.subscriber import ProtoSubscriber
    except ImportError as error:
        raise RuntimeError("eCAL capture requires the eCAL 5 Python runtime for your platform") from error

    from schemas.Pose_pb2 import Pose

    trace_path = Path(trace_path)
    trace_path.parent.mkdir(parents=True, exist_ok=True)

    def callback(topic_name, pose, timestamp):
        point = {
            "timestamp": timestamp,
            "latitude": pose.lat_lon_ht.latitude_deg,
            "longitude": pose.lat_lon_ht.longitude_deg,
            "yaw": pose.orientation.yaw_rad,
        }
        with trace_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(point) + "\n")

    ecal_core.initialize([sys.argv[0]], "Map Labelling Toolkit")
    try:
        subscriber = ProtoSubscriber(topic, Pose)
        subscriber.set_callback(callback)
        print(f"Listening on {topic}; writing to {trace_path}", flush=True)
        while ecal_core.ok():
            time.sleep(0.01)
    except KeyboardInterrupt:
        pass
    finally:
        ecal_core.finalize()
