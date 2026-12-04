"""Compatibility entry point for a session under outputs/."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from map_labelling_toolkit.cli import main

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("session")
    args = parser.parse_args()
    output = Path("outputs") / args.session
    main(["label", str(output / "data_log.ndjson"), "-o", str(output), "--session-name", args.session])
