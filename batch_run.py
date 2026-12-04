"""Play eCAL recordings and run both map labelling stages."""
import argparse
import signal
import subprocess
import sys
import time
from pathlib import Path

from config import ECAL_FILES_LIST, ECAL_UNLIMITED_SPEED

SCRIPTS = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", type=Path, default=ECAL_FILES_LIST,
                        help="One eCAL recording path per line")
    parser.add_argument("--unlimited", action="store_true", default=ECAL_UNLIMITED_SPEED,
                        help="Play each eCAL recording as fast as possible")
    args = parser.parse_args()
    try:
        paths = [Path(line.strip()) for line in args.list.read_text(encoding="utf-8").splitlines()
                 if line.strip() and not line.lstrip().startswith("#")]
        if not paths:
            parser.error(f"No recordings listed in {args.list}")
        for recording in paths:
            if not recording.exists():
                raise FileNotFoundError(recording)
            session = recording.name
            trace = Path("outputs") / session / "data_log.ndjson"
            if trace.exists():
                raise FileExistsError(f"Recording output already exists: {trace}")
            playback = ["ecal_play", "-m", str(recording)]
            if args.unlimited:
                playback.append("-u")
            subscriber_args = [sys.executable, str(SCRIPTS / "subscriber.py"), session]
            with subprocess.Popen(subscriber_args) as subscriber:
                try:
                    time.sleep(2)
                    if subscriber.poll() is not None:
                        raise RuntimeError(f"Could not start eCAL capture for {recording}")
                    subprocess.run(playback, check=True)
                    time.sleep(0.25)
                finally:
                    if subscriber.poll() is None:
                        subscriber.send_signal(signal.SIGINT)
                        try:
                            subscriber.wait(timeout=5)
                        except subprocess.TimeoutExpired:
                            subscriber.terminate()
            for script in ("viz.py", "sd_map_gen.py"):
                subprocess.run([sys.executable, str(SCRIPTS / script), session], check=True)
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
